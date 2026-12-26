#!/usr/bin/env python3
"""
Week 2 Lab (Zero-root, Pure Python 3):
SDN Controller & OpenFlow Switch Flow-Table Simulator.

Demonstrates:
1. Control plane / data plane separation (OpenFlow PACKET_IN & FLOW_MOD)
2. Priority-based match-action flow table lookup with packet/byte counters
3. Multi-tenant isolation (Tenant A vs Tenant B) & ACL drop policies
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class Packet:
    src_ip: str
    dst_ip: str
    dst_port: int
    tenant_vni: int
    size_bytes: int = 128


@dataclass
class FlowEntry:
    priority: int
    match_tenant: Optional[int] = None
    match_src: Optional[str] = None
    match_dst: Optional[str] = None
    match_dport: Optional[int] = None
    action: str = "DROP"        # "FORWARD:<port>" or "DROP"
    packets: int = 0
    bytes_matched: int = 0

    def matches(self, pkt: Packet) -> bool:
        if self.match_tenant is not None and self.match_tenant != pkt.tenant_vni:
            return False
        if self.match_src is not None and self.match_src != pkt.src_ip:
            return False
        if self.match_dst is not None and self.match_dst != pkt.dst_ip:
            return False
        if self.match_dport is not None and self.match_dport != pkt.dst_port:
            return False
        return True


class SDNController:
    """Logically centralized SDN controller with tenant isolation & ACL rules."""

    def __init__(self, host_ports: Dict[Tuple[int, str], int]) -> None:
        # Maps (tenant_vni, ip) -> switch egress port
        self.host_ports = host_ports
        # Blocked destination ports per tenant
        self.blocked_ports: Dict[int, set] = {100: {23}}  # Block Telnet (23) in Tenant 100
        self.packet_in_count = 0

    def handle_packet_in(self, switch: "OpenFlowSwitch", pkt: Packet) -> str:
        self.packet_in_count += 1
        print(
            f"  [PACKET_IN -> Controller] SW={switch.dpid} VNI={pkt.tenant_vni} "
            f"{pkt.src_ip} -> {pkt.dst_ip}:{pkt.dst_port}"
        )

        # Security ACL check
        if pkt.dst_port in self.blocked_ports.get(pkt.tenant_vni, set()):
            rule = FlowEntry(
                priority=200,
                match_tenant=pkt.tenant_vni,
                match_dport=pkt.dst_port,
                action="DROP",
            )
            switch.install_flow(rule)
            print(f"  [FLOW_MOD <- Controller] Installed priority=200 DROP (VNI={pkt.tenant_vni}, dport={pkt.dst_port})")
            return rule.action

        # Multi-tenant forwarding check (cannot cross VNI boundaries)
        out_port = self.host_ports.get((pkt.tenant_vni, pkt.dst_ip))
        if out_port is None:
            rule = FlowEntry(
                priority=150,
                match_tenant=pkt.tenant_vni,
                match_dst=pkt.dst_ip,
                action="DROP",
            )
            switch.install_flow(rule)
            print(f"  [FLOW_MOD <- Controller] Installed priority=150 DROP (tenant isolation miss)")
            return rule.action

        rule = FlowEntry(
            priority=100,
            match_tenant=pkt.tenant_vni,
            match_dst=pkt.dst_ip,
            action=f"FORWARD:port{out_port}",
        )
        switch.install_flow(rule)
        print(f"  [FLOW_MOD <- Controller] Installed priority=100 {rule.action} (VNI={pkt.tenant_vni}, dst={pkt.dst_ip})")
        return rule.action


@dataclass
class OpenFlowSwitch:
    dpid: str
    controller: SDNController
    flow_table: List[FlowEntry] = field(default_factory=list)
    table_hits: int = 0
    table_misses: int = 0

    def install_flow(self, entry: FlowEntry) -> None:
        self.flow_table.append(entry)
        # Keep flow table sorted by descending priority (highest priority wins)
        self.flow_table.sort(key=lambda e: e.priority, reverse=True)

    def process_packet(self, pkt: Packet) -> str:
        for entry in self.flow_table:
            if entry.matches(pkt):
                self.table_hits += 1
                entry.packets += 1
                entry.bytes_matched += pkt.size_bytes
                return entry.action

        # Table miss -> escalate to controller via OpenFlow PACKET_IN
        self.table_misses += 1
        action = self.controller.handle_packet_in(self, pkt)
        # Re-match newly installed rule so counters stay accurate
        for entry in self.flow_table:
            if entry.matches(pkt):
                entry.packets += 1
                entry.bytes_matched += pkt.size_bytes
                return entry.action
        return action

    def dump_table(self) -> None:
        print(f"\n=== Flow Table on {self.dpid} (hits={self.table_hits}, misses={self.table_misses}) ===")
        print(f"{'Prio':>4} {'VNI':>5} {'DstIP':<12} {'DPort':>6} {'Action':<16} {'Pkts':>5} {'Bytes':>7}")
        print("-" * 64)
        for e in self.flow_table:
            vni = str(e.match_tenant) if e.match_tenant is not None else "*"
            dst = e.match_dst if e.match_dst is not None else "*"
            dport = str(e.match_dport) if e.match_dport is not None else "*"
            print(f"{e.priority:>4} {vni:>5} {dst:<12} {dport:>6} {e.action:<16} {e.packets:>5} {e.bytes_matched:>7}")


def main() -> None:
    host_directory = {
        (100, "10.0.1.1"): 1,
        (100, "10.0.1.2"): 2,
        (200, "10.0.1.1"): 3,  # Same IP allowed in different tenant VNI!
        (200, "10.0.1.2"): 4,
    }
    controller = SDNController(host_directory)
    sw = OpenFlowSwitch(dpid="OVS-Leaf-1", controller=controller)

    traffic = [
        Packet("10.0.1.1", "10.0.1.2", dst_port=80, tenant_vni=100, size_bytes=256),  # Miss -> Install FWD
        Packet("10.0.1.1", "10.0.1.2", dst_port=80, tenant_vni=100, size_bytes=512),  # Hit -> FWD:port2
        Packet("10.0.1.1", "10.0.1.2", dst_port=23, tenant_vni=100, size_bytes=64),   # Matches FWD? Wait!
        Packet("10.0.1.1", "10.0.1.2", dst_port=80, tenant_vni=200, size_bytes=256),  # Miss -> Tenant 200 FWD:port4
        Packet("10.0.1.1", "10.0.9.9", dst_port=80, tenant_vni=100, size_bytes=128),  # Miss -> DROP (unknown)
        Packet("10.0.1.1", "10.0.1.2", dst_port=443, tenant_vni=200, size_bytes=300), # Hit -> FWD:port4
    ]

    # Pre-install a high-priority Telnet ACL rule proactively (classic SDN proactive rule)
    print("=== Proactive Controller Rule ===")
    sw.install_flow(FlowEntry(priority=200, match_tenant=100, match_dport=23, action="DROP"))
    print("Installed proactive priority=200 DROP for VNI=100 Telnet (dport=23).")

    print("\n=== Processing Packet Stream ===")
    for i, pkt in enumerate(traffic, 1):
        action = sw.process_packet(pkt)
        print(
            f"[PKT #{i}] VNI={pkt.tenant_vni} {pkt.src_ip}->{pkt.dst_ip}:{pkt.dst_port}  =>  {action}"
        )

    sw.dump_table()
    print(f"\nTotal PACKET_IN messages sent to controller: {controller.packet_in_count}")


if __name__ == "__main__":
    main()

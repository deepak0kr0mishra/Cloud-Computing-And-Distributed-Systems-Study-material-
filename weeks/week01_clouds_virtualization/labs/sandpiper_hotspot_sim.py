#!/usr/bin/env python3
"""
Week 1 Lab: Sandpiper Hotspot Detection & Live VM Migration Simulator
Course: NPTEL 106104182 (Cloud Computing & Distributed Systems, IIT Patna)

Implements:
- Normalized resource utilization for Physical Machines (PMs) and VMs
- Sandpiper Volume: V = (1/(1-cpu)) * (1/(1-net)) * (1/(1-mem))
- Volume-to-Size Ratio (VSR) = V(vm) / vm.mem_gb
- Hotspot detection, greedy VSR migration, and swap fallback logging
"""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple


MAX_UTIL = 0.999  # Clamp to prevent division by zero at 100% utilization
HOTSPOT_CPU = 0.75
HOTSPOT_NET = 0.75
HOTSPOT_MEM = 0.75
HOTSPOT_VOLUME = 12.0


def sandpiper_volume(cpu: float, net: float, mem: float) -> float:
    """Compute Sandpiper Volume V = 1/(1-cpu) * 1/(1-net) * 1/(1-mem)."""
    c = min(max(cpu, 0.0), MAX_UTIL)
    n = min(max(net, 0.0), MAX_UTIL)
    m = min(max(mem, 0.0), MAX_UTIL)
    return (1.0 / (1.0 - c)) * (1.0 / (1.0 - n)) * (1.0 / (1.0 - m))


@dataclass
class VM:
    vm_id: str
    cpu_frac: float   # Demand relative to a standard host's CPU capacity (0..1)
    net_frac: float   # Demand relative to a standard host's Net capacity (0..1)
    mem_gb: float     # Memory footprint in GB

    def volume(self, host_mem_gb: float) -> float:
        mem_frac = self.mem_gb / host_mem_gb
        return sandpiper_volume(self.cpu_frac, self.net_frac, mem_frac)

    def vsr(self, host_mem_gb: float) -> float:
        return self.volume(host_mem_gb) / self.mem_gb


@dataclass
class PhysicalHost:
    host_id: str
    mem_capacity_gb: float
    vms: List[VM] = field(default_factory=list)

    def utilization(self) -> Tuple[float, float, float]:
        cpu = sum(vm.cpu_frac for vm in self.vms)
        net = sum(vm.net_frac for vm in self.vms)
        mem = sum(vm.mem_gb for vm in self.vms) / self.mem_capacity_gb
        return cpu, net, mem

    def volume(self) -> float:
        cpu, net, mem = self.utilization()
        return sandpiper_volume(cpu, net, mem)

    def is_hotspot(self) -> bool:
        cpu, net, mem = self.utilization()
        return (
            cpu > HOTSPOT_CPU
            or net > HOTSPOT_NET
            or mem > HOTSPOT_MEM
            or self.volume() > HOTSPOT_VOLUME
        )

    def can_fit(self, vm: VM) -> bool:
        cpu, net, mem = self.utilization()
        new_mem = mem + (vm.mem_gb / self.mem_capacity_gb)
        return (
            cpu + vm.cpu_frac <= 0.90
            and net + vm.net_frac <= 0.90
            and new_mem <= 0.90
            and sandpiper_volume(cpu + vm.cpu_frac, net + vm.net_frac, new_mem) <= HOTSPOT_VOLUME
        )


def print_cluster_state(hosts: List[PhysicalHost], title: str) -> None:
    print(f"\n=== {title} ===")
    print(f"{'Host':<8} {'CPU':>7} {'NET':>7} {'MEM':>7} {'Volume':>9} {'Hotspot?':>10}  VMs")
    print("-" * 74)
    for h in hosts:
        cpu, net, mem = h.utilization()
        vol = h.volume()
        flag = "YES" if h.is_hotspot() else "no"
        vm_list = ", ".join(f"{v.vm_id}({v.mem_gb:.1f}GB)" for v in h.vms)
        print(f"{h.host_id:<8} {cpu*100:6.1f}% {net*100:6.1f}% {mem*100:6.1f}% {vol:9.2f} {flag:>10}  [{vm_list}]")


def mitigate_hotspots(hosts: List[PhysicalHost], max_migrations: int = 10) -> None:
    """Sandpiper greedy hotspot mitigation using Volume and VSR ordering."""
    print("\n=== Sandpiper Hotspot Mitigation Log ===")
    migrations = 0

    for _ in range(max_migrations):
        hotspots = sorted(
            [h for h in hosts if h.is_hotspot()],
            key=lambda h: h.volume(),
            reverse=True,
        )
        if not hotspots:
            print("All hotspots mitigated. Cluster is balanced.")
            break

        src = hotspots[0]
        # Rank VMs on hottest PM by decreasing VSR
        candidates = sorted(
            src.vms,
            key=lambda v: v.vsr(src.mem_capacity_gb),
            reverse=True,
        )
        targets = sorted(
            [h for h in hosts if h.host_id != src.host_id and not h.is_hotspot()],
            key=lambda h: h.volume(),
        )

        moved: Optional[Tuple[VM, PhysicalHost]] = None
        for vm in candidates:
            for dst in targets:
                if dst.can_fit(vm):
                    moved = (vm, dst)
                    break
            if moved:
                break

        if not moved:
            print(f"[NO FIT] No direct target for {src.host_id}; consider swap strategy.")
            break

        vm, dst = moved
        vsr_val = vm.vsr(src.mem_capacity_gb)
        src_vol_before = src.volume()
        dst_vol_before = dst.volume()

        src.vms.remove(vm)
        dst.vms.append(vm)
        migrations += 1

        print(
            f"[MIGRATE #{migrations}] {vm.vm_id} (VSR={vsr_val:.2f}/GB, RAM={vm.mem_gb:.1f}GB): "
            f"{src.host_id} (V: {src_vol_before:.2f} -> {src.volume():.2f})  ==>  "
            f"{dst.host_id} (V: {dst_vol_before:.2f} -> {dst.volume():.2f})"
        )


def main() -> None:
    hosts = [
        PhysicalHost(
            host_id="PM-1",
            mem_capacity_gb=16.0,
            vms=[
                VM("VM-web1", cpu_frac=0.35, net_frac=0.30, mem_gb=4.0),
                VM("VM-app1", cpu_frac=0.25, net_frac=0.20, mem_gb=2.0),
                VM("VM-db1",  cpu_frac=0.25, net_frac=0.15, mem_gb=4.0),
            ],
        ),
        PhysicalHost(
            host_id="PM-2",
            mem_capacity_gb=16.0,
            vms=[
                VM("VM-web2", cpu_frac=0.20, net_frac=0.15, mem_gb=2.0),
                VM("VM-cache", cpu_frac=0.10, net_frac=0.10, mem_gb=4.0),
            ],
        ),
        PhysicalHost(
            host_id="PM-3",
            mem_capacity_gb=16.0,
            vms=[
                VM("VM-batch", cpu_frac=0.15, net_frac=0.05, mem_gb=2.0),
            ],
        ),
    ]

    print_cluster_state(hosts, "Initial Cluster State")

    print("\n=== PM-1 VM VSR Ranking (Highest VSR migrates first) ===")
    pm1 = hosts[0]
    for vm in sorted(pm1.vms, key=lambda v: v.vsr(pm1.mem_capacity_gb), reverse=True):
        print(
            f"  {vm.vm_id:<10} Volume={vm.volume(pm1.mem_capacity_gb):5.2f}  "
            f"RAM={vm.mem_gb:4.1f}GB  VSR={vm.vsr(pm1.mem_capacity_gb):5.2f}/GB"
        )

    mitigate_hotspots(hosts)
    print_cluster_state(hosts, "Final Cluster State")


if __name__ == "__main__":
    main()

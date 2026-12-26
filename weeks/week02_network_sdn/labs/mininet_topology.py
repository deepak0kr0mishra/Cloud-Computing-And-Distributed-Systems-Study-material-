#!/usr/bin/env python3
r"""
Week 2 Lab (Optional - requires root + Mininet + Open vSwitch):
Multi-Tenant Leaf-Spine OVS Topology in Mininet.

Topology:
    [s1: spine]
     /       \
 [l1:leaf] [l2:leaf]
  /    \     /    \
t1_h1 t2_h1 t1_h2 t2_h2

Tenants:
- Tenant 1 (VLAN/tag 100): t1_h1 (10.0.1.1) <-> t1_h2 (10.0.1.2)
- Tenant 2 (VLAN/tag 200): t2_h1 (10.0.2.1) <-> t2_h2 (10.0.2.2)

Usage:
    sudo python3 weeks/week02_network_sdn/labs/mininet_topology.py
"""

import sys


def run_mininet() -> None:
    try:
        from mininet.net import Mininet
        from mininet.node import OVSSwitch, Controller
        from mininet.topo import Topo
        from mininet.link import TCLink
        from mininet.cli import CLI
        from mininet.log import setLogLevel, info
    except ImportError:
        print(
            "Mininet is not installed in this environment.\n"
            "Install it on Ubuntu with:\n"
            "  sudo apt update && sudo apt install -y mininet openvswitch-switch\n"
            "Or run the zero-root pure-Python simulator instead:\n"
            "  python3 weeks/week02_network_sdn/labs/sdn_flow_sim.py",
            file=sys.stderr,
        )
        sys.exit(1)

    class MultiTenantLeafSpine(Topo):
        def build(self) -> None:
            spine = self.addSwitch("s1", cls=OVSSwitch)
            leaf1 = self.addSwitch("l1", cls=OVSSwitch)
            leaf2 = self.addSwitch("l2", cls=OVSSwitch)

            # Tenant 1 hosts (10.0.1.0/24)
            t1_h1 = self.addHost("t1h1", ip="10.0.1.1/24")
            t1_h2 = self.addHost("t1h2", ip="10.0.1.2/24")

            # Tenant 2 hosts (10.0.2.0/24)
            t2_h1 = self.addHost("t2h1", ip="10.0.2.1/24")
            t2_h2 = self.addHost("t2h2", ip="10.0.2.2/24")

            # Fabric links
            self.addLink(spine, leaf1, bw=100, delay="1ms")
            self.addLink(spine, leaf2, bw=100, delay="1ms")

            # Host access links
            self.addLink(leaf1, t1_h1, bw=50)
            self.addLink(leaf1, t2_h1, bw=50)
            self.addLink(leaf2, t1_h2, bw=50)
            self.addLink(leaf2, t2_h2, bw=50)

    setLogLevel("info")
    net = Mininet(
        topo=MultiTenantLeafSpine(),
        switch=OVSSwitch,
        controller=Controller,
        link=TCLink,
        autoSetMacs=True,
    )
    net.start()
    info("*** Testing reachability across multi-tenant leaf-spine fabric ***\n")
    net.pingAll()
    info("*** Dropping into Mininet CLI (type 'exit' to stop) ***\n")
    CLI(net)
    net.stop()


if __name__ == "__main__":
    run_mininet()

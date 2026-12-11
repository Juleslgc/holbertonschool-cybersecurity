#!/usr/bin/env python3

class TargetDossier:
    def __init__(self,
                 ip="",
                 vt_data=None,
                 abuse_data=None,
                 nmap_ports=None,
                 shodan_data=None):
        self.ip = ip
        self.vt_data = vt_data if vt_data is not None else {}
        self.abuse_data = abuse_data if abuse_data is not None else {}
        self.nmap_ports = nmap_ports if nmap_ports is not None else []
        self.shodan_data = shodan_data if shodan_data is not None else {}

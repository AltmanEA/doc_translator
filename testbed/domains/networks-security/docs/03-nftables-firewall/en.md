=== Simple firewall ===

{{Pkg|nftables}} comes with a simple and secure firewall configuration stored in the {{ic|/etc/nftables.conf}} file.

The {{ic|nftables.service}} will load rules from that file when [[start/enable|started or enabled]].

== Configuration ==

nftables userspace utility {{ic|nft}} performs most of the rule-set evaluation before handing rule-sets to the kernel. Rules are stored in chains, which in turn are stored in tables. The following sections indicate how to create and modify these constructs.

To read input from a file use the {{ic|-f}}/{{ic|--file}} option:

 # nft --file ''filename''

Note that any rules already loaded are '''not''' automatically flushed.

See {{man|8|nft}} for a complete list of all commands.

=== Tables ===

Tables are containers for [[#Chains]], [[#Sets]], and others; they serve only to namespace, scope, and organise those.

There are no special or magic table names. Generally, tools create tables bearing their own name (e.g. [[Firewalld]] creates and only modifies the {{ic|firewalld}} table), so it may be a good idea to name a manual table something generic like {{ic|firewall}} ([https://wiki.nftables.org/wiki-nftables/index.php/Simple_ruleset_for_a_server example]).

Each table can contain many different types of rules (e.g. both {{ic|filter}} and {{ic|nat}}), but only applies to packets of a single family among the following:

{| class="wikitable"
! nftables family || Equivalent iptables utility
|-
| {{ic|ip}} (default if omitted) || {{man|8|iptables}}
|-
| {{ic|ip6}} || {{man|8|ip6tables}}
|- 
| {{ic|inet}} || Combined {{man|8|iptables}} and {{man|8|ip6tables}}
|-
| {{ic|arp}} || {{man|8|arptables|url=https://man.archlinux.org/man/arptables-nft.8}}
|-
| {{ic|bridge}} || {{man|8|ebtables|url=https://man.archlinux.org/man/ebtables-nft.8}}
|-
|}

To create one rule that applies to both IPv4 and IPv6, use {{ic|inet}}. {{ic|inet}} allows for the unification of the {{ic|ip}} and {{ic|ip6}} families to make defining rules for both easier.

See {{man|8|nft|ADDRESS FAMILIES}} for a complete description of address families.

{{Tip|Unlike tables in [[iptables]], there are no built-in tables in nftables.}}

==== Basic commands ====

; Listing all tables
:{{bc|# nft list tables}}
;Adding a new table
:{{bc|# nft add table ''family_type'' ''table_name''}}
{{Tip|Use {{ic|create}} instead of {{ic|add}} if you want the command to succeed even if the table already exists.}}
;Listing all chains and rules of a table
:{{bc|# nft list table ''family_type'' ''table_name''}}

For example, to list all the rules of the {{ic|my_table}} table of the {{ic|inet}} family:

 # nft list table inet my_table

; Emptying a table (chains ''and'' rules)
:{{bc|# nft flush table ''family_type'' ''table_name''}}
; Deleting a table
:{{bc|# nft delete table ''family_type'' ''table_name''}}
{{Tip|Use {{ic|destroy}} instead of {{ic|delete}} if you want the command to succeed even if the table does not exist.}}

=== Chains ===

A chain is a collection of [[#Rules]] to be applied to packets.
Packets flow left to right in [https://wiki.nftables.org/wiki-nftables/index.php/Netfilter_hooks#Netfilter_hooks_into_Linux_networking_packet_flows the traffic flow diagram]; every time one reaches a "[https://wiki.nftables.org/wiki-nftables/index.php/Netfilter_hooks#Hooks_by_family_and_chain_type hook]" ({{ic|ingress}}, {{ic|prerouting}}, {{ic|input}}...), all "base" chains associated with that hook are processed.
(Thus, chains are implicitly ordered by hook type.)

The various properties and uses of chains, as well as how to manipulate them, are very well documented in the [https://wiki.nftables.org/wiki-nftables/index.php/Configuring_chains#Adding_base_chains Configuring chains] article on Netfilter's wiki.

Note however that the priority value of a chain orders it not only relative to other chains, but [https://wiki.nftables.org/wiki-nftables/index.php/Netfilter_hooks#Priority_within_hook also relative to some of the kernel's processing], in particular connection tracking.
The earlier a packet is dropped, the less work is wasted; but also, the less information about the packet is available.

=== Rules ===

Basics of rules' structure and related commands are described by [https://wiki.nftables.org/wiki-nftables/index.php/Simple_rule_management Simple rule management] on Netfilter's wiki.

Rules consist of [https://wiki.nftables.org/wiki-nftables/index.php/Main_Page#Expressions:_Matching_packets expressions] followed by [https://wiki.nftables.org/wiki-nftables/index.php/Main_Page#Statements:_Acting_on_packet_matches statements].

The most common kind of statement is "verdict statements": {{ic|accept}}, {{ic|drop}}, {{ic|queue}}, {{ic|continue}}, {{ic|return}}, {{ic|jump ''chain_name''}}, and {{ic|goto ''chain_name''}}. Other statements than verdict statements are possible; see {{man|8|nft|STATEMENTS}}.

==== Expressions ====

There are various expressions available in nftables and, for the most part, coincide with their iptables counterparts. The most noticeable difference is that there are no generic or implicit matches. A generic match was one that was always available, such as {{ic|--protocol}} or {{ic|--source}}. Implicit matches were protocol-specific, such as {{ic|--sport}} when a packet was determined to be TCP.

See also [https://wiki.nftables.org/wiki-nftables/index.php/Building_rules_through_expressions Building rules through expressions] on the Netfilter wiki.

The following is an incomplete list of the matches available:

* meta    (meta properties, e.g. interfaces)
* icmp    (ICMP protocol)
* icmpv6  (ICMPv6 protocol)
* ip      (IP protocol)
* ip6     (IPv6 protocol)
* tcp     (TCP protocol)
* udp     (UDP protocol)
* sctp    (SCTP protocol)
* ct      (connection tracking)

The following is an incomplete list of match arguments (for a more complete list, see {{man|8|nft}}):

{{bc|<nowiki>
meta:
  iif <input interface INDEX>
  oif <output interface INDEX>
  iifname <input interface NAME>
  oifname <output interface NAME>

icmp:
  type <icmp type>

icmpv6:
  type <icmpv6 type>

ip:
  protocol <protocol>
  daddr <destination address>
  saddr <source address>

ip6:
  daddr <destination address>
  saddr <source address>

tcp:
  dport <destination port>
  sport <source port>

udp:
  dport <destination port>
  sport <source port>

sctp:
  dport <destination port>
  sport <source port>

ct:
  state <new | established | related | invalid>
</nowiki>}}

In a way, iif and oif versus iifname and oifname are similar to static versus dynamic. Or the programming concept of definition versus declaration. Or to early binding versus delayed binding. See [https://serverfault.com/questions/1059391/nftables-error-interface-does-not-exist-after-reboot a use case and a link to further explanation].

=== Sets ===

[https://wiki.nftables.org/wiki-nftables/index.php/Sets Sets are named or anonymous], and consist of one or more elements, separated by commas, enclosed by curly braces. Anonymous sets are embedded in rules and cannot be updated, you must delete and re-add the rule. E.g., you cannot just remove "http" from the dports set in the following:

 # nft add rule ip6 filter input tcp dport {telnet, http, https} accept

Named sets can be updated, and can be typed and flagged. ''sshguard'' uses named sets for the IP addresses of blocked hosts.

 table ip sshguard {
        set attackers {
                type ipv4_addr
                flags interval
                elements = { 1.2.3.4 }
        }

To ''add'' or ''delete'' elements from the set, use:

 # nft add element ip sshguard attackers { 5.6.7.8/32 }
 # nft delete element ip sshguard attackers { 1.2.3.4/32 }

Note the type ''ipv4_addr'' can include a CIDR netmask (the {{ic|/32}} here is not necessary, but is included for completeness' sake). Note also, the set defined here by {{ic|TABLE ip sshguard { SET attackers }<nowiki/>}} is addressed as {{ic|ip sshguard attackers}}.

{{Tip|[[systemd-networkd]] connections can be configured to populate predefined named sets with host IP addresses, network prefixes and interface indexes. See the description of {{ic|NFTSet{{=}}}} in {{man|5|systemd.network|[ADDRESS] SECTION OPTIONS}} for details and [[#Dynamic named sets using systemd-networkd]] for an example.}}

=== Atomic reloading ===

Flush the current ruleset:

 # echo "flush ruleset" > /tmp/nftables 

Dump the current ruleset:

 # nft -s list ruleset >> /tmp/nftables

Now you can edit {{ic|/tmp/nftables}} and apply your changes with:

 # nft -f /tmp/nftables

== Examples ==

=== Workstation ===

{{hc|/etc/nftables.conf|2=<nowiki>
flush ruleset

table inet my_table {
	set LANv4 {
		type ipv4_addr
		flags interval

		elements = { 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16, 169.254.0.0/16 }
	}
	set LANv6 {
		type ipv6_addr
		flags interval

		elements = { fd00::/8, fe80::/10 }
	}

	chain my_input_lan {
		udp sport 1900 udp dport >= 1024 meta pkttype unicast limit rate 4/second burst 20 packets accept comment "Accept UPnP IGD port mapping reply"

		udp sport netbios-ns udp dport >= 1024 meta pkttype unicast accept comment "Accept Samba Workgroup browsing replies"

	}

	chain my_input {
		type filter hook input priority filter; policy drop;

		iif lo accept comment "Accept any localhost traffic"
		ct state invalid drop comment "Drop invalid connections"
		fib daddr . iif type != { local, broadcast, multicast } drop comment "Drop packets if the destination IP address is not configured on the incoming interface (strong host model)"
		ct state { established, related } accept comment "Accept traffic originated from us"

		meta l4proto { icmp, ipv6-icmp } accept comment "Accept ICMP"
		ip protocol igmp accept comment "Accept IGMP"

		udp dport mdns ip6 daddr ff02::fb accept comment "Accept mDNS"
		udp dport mdns ip daddr 224.0.0.251 accept comment "Accept mDNS"

		ip6 saddr @LANv6 jump my_input_lan comment "Connections from private IP address ranges"
		ip saddr @LANv4 jump my_input_lan comment "Connections from private IP address ranges"

		counter comment "Count any other traffic"
	}

	chain my_forward {
		type filter hook forward priority filter; policy drop;
		# Drop everything forwarded to us. We do not forward. That is routers job.
	}

	chain my_output {
		type filter hook output priority filter; policy accept;
		# Accept every outbound connection
	}

}
</nowiki>}}

{{Tip|When using [[systemd-networkd]] and connected to a local network, you can avoid hardcoding the network subnets by using the {{man|5|systemd.network}} option {{ic|NFTSet{{=}}}} to get the network prefixes of a connection. See [[#Dynamic named sets using systemd-networkd]].}}

=== Server ===

{{hc|/etc/nftables.conf|2=<nowiki>
flush ruleset

table inet my_table {
	set LANv4 {
		type ipv4_addr
		flags interval

		elements = { 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16, 169.254.0.0/16 }
	}
	set LANv6 {
		type ipv6_addr
		flags interval

		elements = { fd00::/8, fe80::/10 }
	}

	chain my_input_lan {
		meta l4proto { tcp, udp } th dport 2049 accept comment "Accept NFS"

		udp dport netbios-ns accept comment "Accept NetBIOS Name Service (nmbd)"
		udp dport netbios-dgm accept comment "Accept NetBIOS Datagram Service (nmbd)"
		tcp dport netbios-ssn accept comment "Accept NetBIOS Session Service (smbd)"
		tcp dport microsoft-ds accept comment "Accept Microsoft Directory Service (smbd)"

		udp sport { bootpc, 4011 } udp dport { bootps, 4011 } accept comment "Accept PXE"
		udp dport tftp accept comment "Accept TFTP"
	}

	chain my_input {
		type filter hook input priority filter; policy drop;

		iif lo accept comment "Accept any localhost traffic"
		ct state invalid drop comment "Drop invalid connections"
		fib daddr . iif type != { local, broadcast, multicast } drop comment "Drop packets if the destination IP address is not configured on the incoming interface (strong host model)"
		ct state { established, related } accept comment "Accept traffic originated from us"

		meta l4proto { icmp, ipv6-icmp } accept comment "Accept ICMP"
		ip protocol igmp accept comment "Accept IGMP"

		udp dport mdns ip6 daddr ff02::fb accept comment "Accept mDNS"
		udp dport mdns ip daddr 224.0.0.251 accept comment "Accept mDNS"

		ip6 saddr @LANv6 jump my_input_lan comment "Connections from private IP address ranges"
		ip saddr @LANv4 jump my_input_lan comment "Connections from private IP address ranges"

		tcp dport ssh accept comment "Accept SSH on port 22"

		tcp dport ipp accept comment "Accept IPP/IPPS on port 631"

		meta l4proto { tcp, udp } th dport { http, https, 8008, 8080 } accept comment "Accept HTTP (ports 80, 443, 8008, 8080)"

		udp sport bootpc udp dport bootps ip saddr 0.0.0.0 ip daddr 255.255.255.255 accept comment "Accept DHCPDISCOVER (for DHCP-Proxy)"
	}

	chain my_forward {
		type filter hook forward priority filter; policy drop;
		# Drop everything forwarded to us. We do not forward. That is routers job.
	}

	chain my_output {
		type filter hook output priority filter; policy accept;
		# Accept every outbound connection
	}

}
</nowiki>}}

=== Limit rate ===

{{bc|1=<nowiki>
table inet my_table {
	chain my_input {
		type filter hook input priority filter; policy drop;

		iif lo accept comment "Accept any localhost traffic"
		ct state invalid drop comment "Drop invalid connections"
		fib daddr . iif type != { local, broadcast, multicast } drop comment "Drop packets if the destination IP address is not configured on the incoming interface (strong host model)"

		meta l4proto icmp icmp type echo-request limit rate over 10/second burst 4 packets drop comment "No ping floods"
		meta l4proto ipv6-icmp icmpv6 type echo-request limit rate over 10/second burst 4 packets drop comment "No ping floods"

		ct state { established, related } accept comment "Accept traffic originated from us"

		meta l4proto { icmp, ipv6-icmp } accept comment "Accept ICMP"
		ip protocol igmp accept comment "Accept IGMP"

		tcp dport ssh ct state new limit rate 15/minute accept comment "Avoid brute force on SSH"

	}

}
</nowiki>}}

=== Jump ===

When using jumps in configuration file, it is necessary to define the target chain first. Otherwise one could end up with {{ic|Error: Could not process rule: No such file or directory}}.

{{bc|1=<nowiki>
table inet my_table {
    chain web {
        tcp dport http accept
        tcp dport 8080 accept
    }
    chain my_input {
        type filter hook input priority filter;
        ip saddr 10.0.2.0/24 jump web
        drop
    }
}
</nowiki>}}

=== Different rules for different interfaces ===

If your box has more than one network interface, and you would like to use different rules for different interfaces, you may want to use a "dispatching" filter chain, and then interface-specific filter chains. For example, let us assume your box acts as a home router, you want to run a web server accessible over the LAN (interface {{ic|enp3s0}}), but not from the public internet (interface {{ic|enp2s0}}), you may want to consider a structure like this:

{{bc|<nowiki>
table inet my_table {
  chain my_input { # this chain serves as a dispatcher
    type filter hook input priority filter; policy drop;

    iif lo accept comment "always accept loopback"
    iifname enp2s0 jump my_input_public
    iifname enp3s0 jump my_input_private
  }
  chain my_input_public { # rules applicable to public interface interface
    ct state {established,related} accept
    ct state invalid drop
    udp dport bootpc accept
    tcp dport bootpc accept
  }
  chain my_input_private {
    ct state {established,related} accept
    ct state invalid drop
    udp dport bootpc accept
    tcp dport bootpc accept
    tcp port http accept
    tcp port https accept
    reject with icmpx port-unreachable comment "all other traffic"
  }
  chain my_output { # we let everything out
    type filter hook output priority filter;
    accept
  }
}
</nowiki>}}

Alternatively you could choose only one {{ic|iifname}} statement, such as for the single upstream interface, and put the default rules for all other interfaces in one place, instead of dispatching for each interface.

=== Masquerading ===

nftables has a special keyword {{ic|masquerade}} "where the source address is automagically set to the address of the output interface" ([https://wiki.nftables.org/wiki-nftables/index.php/Performing_Network_Address_Translation_%28NAT%29#Masquerading source]). This is particularly useful for situations in which the IP address of the interface is unpredictable or unstable, such as the upstream interface of routers connecting to many ISPs. Without it, the Network Address Translation rules would have to be updated every time the IP address of the interface changed.

To use it:

* make sure masquerading is enabled in the kernel (true if you use the default kernel), otherwise during kernel configuration, set {{ic|1=CONFIG_NFT_MASQ=m}}.
* the {{ic|masquerade}} keyword can only be used in chains of type {{ic|nat}}.
* masquerading is a kind of source NAT, so only works in the output path.

Example for a machine with two interfaces: LAN connected to {{ic|enp3s0}}, and public internet connected to {{ic|enp2s0}}:

{{bc|<nowiki>
table inet my_nat {
  chain my_masquerade {
    type nat hook postrouting priority srcnat;
    oifname "enp2s0" masquerade
  }
}
</nowiki>}}

Since the table type is {{ic|inet}} both IPv4 and IPv6 packets will be masqueraded. If you want only ipv4 packets to be masqueraded (since extra adress space of IPv6 makes NAT not required) {{ic|meta nfproto ipv4}} expression can be used infront of {{ic|oifname "enp2s0"}} or the table type can be changed to {{ic|ip}}.

=== NAT with port forwarding ===

This example will masquerade traffic exiting through a WAN interface called eth0 and forward ports 22 and 80 to {{ic|10.0.0.2}}. You will need to set {{ic|net.ipv4.ip_forward}} to {{ic|1}} via [[sysctl]].

{{bc|
table nat {
    chain prerouting {
        type nat hook prerouting priority dstnat;
        iif eth0 tcp dport {22, 80} dnat to 10.0.0.2
    }
    chain postrouting {
        type nat hook postrouting priority srcnat;
        oif eth0 masquerade
    }
}
}}

=== Count new connections per IP ===

Use this snippet to count HTTPS connections:

{{hc|/etc/nftables.conf|
table inet filter {
    set https {
        type ipv4_addr;
        flags dynamic;
        size 65536;
        timeout 60m;
    }

    chain input {
        type filter hook input priority filter;
        ct state new meta l4proto { tcp, udp } th dport 443 update @https { ip saddr counter }
    }
}
}}

To print the counters, run {{ic|nft list set inet filter https}}.

=== Dynamic blackhole ===

Use this snippet to drop all HTTPS connections for 1 minute from a source IP (or /64 IPv6 range) that exceeds the limit of 10/second.

{{hc|/etc/nftables.conf|
table inet dev {
    set blackhole_ipv4 {
        type ipv4_addr;
        flags dynamic, timeout;
        size 65536;
    }
    set blackhole_ipv6 {
        type ipv6_addr;
        flags dynamic, timeout;
        size 65536;
    }

    chain input {
        type filter hook input priority filter; policy accept;
        ct state new meta l4proto { tcp, udp } th dport 443 \
                meter flood_ipv4 size 128000 { ip saddr timeout 10s limit rate over 10/second } \
                add @blackhole_ipv4 { ip saddr timeout 1m }
        ct state new meta l4proto { tcp, udp } th dport 443 \
                meter flood_ipv6 size 128000 { ip6 saddr and ffff:ffff:ffff:ffff:: timeout 10s limit rate over 10/second } \
                add @blackhole_ipv6 { ip6 saddr and ffff:ffff:ffff:ffff:: timeout 1m }

        ip saddr @blackhole_ipv4 counter drop
        ip6 saddr and ffff:ffff:ffff:ffff:: @blackhole_ipv6 counter drop
    }
}
}}

To print the blackholed IPs, run {{ic|nft list set inet dev blackhole_ipv''X''}}.


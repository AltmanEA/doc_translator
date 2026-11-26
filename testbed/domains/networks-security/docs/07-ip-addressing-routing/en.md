=== Manual ===

==== iproute2 ====

{{Style|This section does not fit in [[#Network management]] – it does not ''manage'' anything, it only introduces the {{Pkg|iproute2}} package.}}

[[Wikipedia:iproute2|iproute2]] is a dependency of the {{Pkg|base}} [[meta package]] and provides the {{man|8|ip}} command-line interface, used to manage [[#Network interfaces|network interfaces]], [[#IP addresses|IP addresses]] and the [[#Routing table|routing table]]. Be aware that configuration made using {{ic|ip}} will be lost after a reboot. For persistent configuration, you can automate ''ip'' commands using scripts and [[systemd#Writing unit files|systemd units]]. Also note that {{ic|ip}} commands can generally be abbreviated, for clarity they are however spelled out in this article.

{{Note|Arch Linux has deprecated {{Pkg|net-tools}} in favor of {{Pkg|iproute2}}.[https://archlinux.org/news/deprecation-of-net-tools/] See also [https://dougvitale.wordpress.com/2011/12/21/deprecated-linux-networking-commands-and-their-replacements/ Deprecated Linux networking commands and their replacements].}}

==== Static IP address ====

A static IP address can be configured with most standard [[#Network managers|network managers]] and also [[dhcpcd]].

To manually configure a static IP address, add an IP address as described in [[#IP addresses]], set up your [[#Routing table|routing table]] and [[Domain name resolution|configure your DNS servers]].

==== IP addresses ====

[[Wikipedia:IP address|IP addresses]] are managed using {{man|8|ip-address}}.

List IP addresses:

 $ ip address show

Add an IP address to an interface:

 # ip address add ''address/prefix_len'' broadcast + dev ''interface''

:Note that:

:* the address is given in [[Wikipedia:Classless Inter-Domain Routing#CIDR notation|CIDR notation]] to also supply a [[Wikipedia:Subnetwork|subnet mask]]
:* {{ic|+}} is a special symbol that makes {{ic|ip}} derive the [[Wikipedia:Broadcast address|broadcast address]] from the IP address and the subnet mask

:{{Note|Make sure manually assigned IP addresses do not conflict with DHCP assigned ones.}}

Delete an IP address from an interface:

 # ip address del ''address/prefix_len'' dev ''interface''

Delete all addresses matching a criteria, e.g. of a specific interface:

 # ip address flush dev ''interface''

{{Tip|IPv4 addresses can be calculated with [https://jodies.de/ipcalc ipcalc] ({{Pkg|ipcalc}}).}}

==== Routing table ====

The [[Wikipedia:Routing table|routing table]] is used to determine if you can reach an IP address directly or what gateway (router) you should use. If no other route matches the IP address, the [[Wikipedia:Default gateway|default gateway]] is used.

The routing table is managed using {{man|8|ip-route}}.

''PREFIX'' is either a CIDR notation or {{ic|default}} for the default gateway.

List IPv4 routes:

 $ ip route show

List IPv6 routes:

 $ ip -6 route show

Add a route:

 # ip route add ''PREFIX'' via ''address'' dev ''interface''

Delete a route:

 # ip route del ''PREFIX'' via ''address'' dev ''interface''

=== Automatic ===

{{Expansion|Explain [[Wikipedia:SLAAC|SLAAC]].}}

Automatic network configuration is accomplished using [[Wikipedia:Dynamic Host Configuration Protocol|Dynamic Host Configuration Protocol]] (DHCP). The network's DHCP server provides IP address(es), the default gateway IP address(es) and optionally also DNS name servers upon request 
from the DHCP client.

See [[Router#DNS and DHCP]] for a DHCP server comparison table.

==== Network managers ====

A network manager lets you manage network connection settings in so called network profiles to facilitate switching networks.

{{Tip|You can check if a DHCPv4 server is running with {{Pkg|dhcping}}.}}

{{Note|Each network interface should be managed by only one DHCP client or network manager, so it is advised to run only one DHCP client or network manager on the system.}}

{| class="wikitable sortable"
! rowspan="2"| Software
! colspan="3"| Connection type
! rowspan="2"| [[Network configuration/Wireless#Authentication|Wireless authentication]]
! colspan="3"| IP address, route and DNS management
! colspan="3"| Interface
|-
! [[Network_configuration/Ethernet|Ethernet]]
! PPPoE
! [[Mobile broadband modem|Mobile broadband]]
! Static IP
! DHCP client
! [[Domain name resolution]]
! CLI
! TUI
! GUI
|-
! {{Pkg|dhclient}}<sup>1</sup>
| {{Yes}} || {{No}} || {{No}} || {{No}}<sup>2</sup> || {{Yes}} || {{G|internal}} || {{Yes}} (writes {{ic|/etc/resolv.conf}}) || {{No}} || {{No}} || {{No}}
|-
! [[dhcpcd]]
| {{Yes}} || {{No}} || {{No}} || {{Y|[[dhcpcd#10-wpa_supplicant|Launches wpa_supplicant]]<sup>3</sup>}} || {{Yes}} || {{G|internal}} || {{G|[[dhcpcd#/etc/resolv.conf|Yes]] (uses [[resolvconf]] or writes {{ic|/etc/resolv.conf}})}} || {{No}} || {{No}} || {{G|{{AUR|dhcpcd-ui}}}}
|-
! [[ConnMan]]
| {{Yes}} || {{No|https://web.archive.org/web/20131231103723/https://01.org/jira/browse/CM-63}} || {{Yes}} (via {{aur|ofono}}) || {{Yes}} (via {{Pkg|wpa_supplicant}} or [[ConnMan#Using iwd instead of wpa_supplicant|iwd]]) || {{Yes}} || {{G|internal}} || {{G|[[ConnMan#DNS management|Yes]]}} (runs a builtin resolver and writes {{ic|/etc/resolv.conf}}) || {{G|{{man|1|connmanctl}}}} || {{G|[[ConnMan#Front-ends|Yes]]}} || {{G|[[ConnMan#Front-ends|Yes]]}}
|-
! [[netctl]]
| {{Yes}} || {{G|[[Netctl#Installation|Yes]] (via {{Pkg|ppp}})}} || {{Yes}} (via {{Pkg|ppp}}) || {{Yes}} (via {{Pkg|wpa_supplicant}}) || {{Yes}} || {{G|{{Pkg|dhcpcd}} or {{Pkg|dhclient}}}} || {{G|[[netctl#/etc/resolv.conf|Yes]] (uses [[resolvconf]])}} || {{G|{{man|1|netctl}}}} || {{Y|{{man|1|wifi-menu}}<sup>4</sup>}} || {{No}}
|-
! [[NetworkManager]]
| {{Yes}} || {{G|[[NetworkManager#PPPoE / DSL support|Yes]] (via {{Pkg|ppp}})}} || {{G|[[NetworkManager#Mobile broadband support|Yes]] (via {{Pkg|modemmanager}})}} || {{Yes}} (via {{Pkg|wpa_supplicant}} or [[NetworkManager#Using iwd as the Wi-Fi backend|iwd]]) || {{Yes}} || {{G|internal or {{Pkg|dhcpcd}}<sup>5</sup>}} || {{G|[[NetworkManager#DNS management|Yes]] (uses [[systemd-resolved]], [[resolvconf]] or writes {{ic|/etc/resolv.conf}})}} || {{G|{{man|1|nmcli}}}} || {{G|{{man|1|nmtui}}}} || {{G|[[NetworkManager#Front-ends|Yes]]}}
|-
! style="white-space: nowrap;" | [[systemd-networkd]]
| {{Yes}} || {{No|https://github.com/systemd/systemd/issues/481}} || {{Yes}} (via {{Pkg|modemmanager}}) || {{No|https://github.com/systemd/systemd/issues/32468}}<sup>2</sup> || {{Yes}} || {{G|internal}} || {{Yes}} (uses [[systemd-resolved]]) || {{G|{{man|1|networkctl}}}} || {{No}} || {{No}}
|-
! [[wpa_supplicant]]
| [[Wikipedia:IEEE 802.1X|IEEE 802.1X authentication]] || {{No}} || {{No}} || {{Yes}} || colspan="3" {{No}} || {{G|{{man|8|wpa_cli}}}} || {{No}} || {{G|{{AUR|wpa_supplicant_gui}}}}
|-
! [[iwd]]
| [[Wikipedia:IEEE 802.1X|IEEE 802.1X authentication]] || {{No}} || {{No}} || {{Yes}} || {{G|[[iwd#Enable built-in network configuration|Yes]]}} || {{G|[[iwd#Enable built-in network configuration|internal]]}} || {{G|[[iwd#Select DNS manager|Yes]] (uses [[systemd-resolved]] or [[resolvconf]])}} || {{G|{{man|1|iwctl}}}} || {{G|{{pkg|impala}}}} || {{G|{{AUR|iwgtk}}}}
|}

# No longer maintained as of early 2022. ISC advises no longer using it in production.
# Wireless authentication can be configured separately with [[wpa_supplicant]] or [[iwd]].
# Wireless authentication must be configured separately with [[wpa_supplicant]].
# Only Wi-Fi connections can be managed.
# NetworkManager does not use dhcpcd for DHCPv6, see [[NetworkManager#DHCP client]].

== Network interfaces ==

Network interfaces are managed by [[udev]] and configured by {{man|5|systemd.link}} files. The default configuration assigns names to your [[Wikipedia:Network interface controller|network interface controllers]] using [https://systemd.io/PREDICTABLE_INTERFACE_NAMES/ Predictable Network Interface Names], which prefixes interfaces names with {{ic|en}} (wired/[[Wikipedia:Ethernet|Ethernet]]), {{ic|wl}} (wireless/[[Wikipedia:Wireless LAN|WLAN]]), or {{ic|ww}} (mobile broadband/[[Wikipedia:Wireless WAN|WWAN]]). See {{man|7|systemd.net-naming-scheme}}.

{{Tip|
* The system {{ic|/usr/lib/systemd/network/99-default.link}} is generally sufficient for most cases.
* To change interface names, see [[#Change interface name]] and [[#Revert to traditional interface names]].
* You can run {{ic|udevadm test-builtin net_setup_link ''/sys/path/to/network/device''}} as the root user to diagnose problems with ''.link'' files.
}}

{{Note|
* The predictable network interface names can change after adding or removing a PCIe device if the system firmware decides to renumber the devices. See [https://github.com/systemd/systemd/issues/33347 systemd issue 33347].
* The {{Pkg|iwd}} package contains a ''.link'' file that disables predictable network interface names. Merely having it installed will prevent all network interfaces from being renamed to predictable names. See [[iwd#Wireless device is not renamed by udev]].
}}

=== Listing network interfaces ===

Both wired and wireless interface names can be found via {{ic|ls /sys/class/net}} or {{ic|ip link}}. Note that {{ic|lo}} is the [[Wikipedia:Loopback#Virtual loopback interface|virtual loopback interface]] and not used in making network connections.

Wireless device names can also be retrieved using {{ic|iw dev}}. See also [[/Wireless#Get the name of the interface]].

If your network interface is not listed, make sure your device driver was loaded successfully. See [[/Ethernet#Device driver]] or [[/Wireless#Device driver]].

=== Enabling and disabling network interfaces ===

Network interfaces can be enabled or disabled using {{ic|ip link set ''interface'' up{{!}}down}}, see {{man|8|ip-link}}.

To check the status of the interface {{ic|enp2s0}}:

{{hc|$ ip link show dev enp2s0|
2: enp2s0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc pfifo_fast master br0 state DOWN mode DEFAULT qlen 1000
...
}}

The {{ic|UP}} in {{ic|<BROADCAST,MULTICAST,UP,LOWER_UP>}} is what indicates the interface is up, not the later {{ic|state DOWN}}.

{{Note|If your default route is through interface {{ic|enp2s0}}, taking it down will also remove the route, and bringing it back up will not automatically re-establish the default route.  See [[#Routing table]] for re-establishing it.}}

=== Change interface name ===

{{Expansion|Suggest using an ''alternative name'' (altname), or assigning one, as an alternative to changing the interface name.}}

{{Note|When changing the naming scheme, do not forget to update all network-related configuration files and custom systemd unit files to reflect the change.}}

You can change the device name by defining the name manually with a {{man|5|systemd.link}} file. The file must be ordered lexicographically before {{ic|99-default.link}}, for example:

{{hc|/etc/systemd/network/10-net0.link|2=
[Match]
PermanentMACAddress=aa:bb:cc:dd:ee:ff

[Link]
Name=net0
}}

Alternatively, a udev rule can be used:

{{hc|/etc/udev/rules.d/10-network.rules|2=
SUBSYSTEM=="net", ACTION=="add", ATTR{address}=="aa:bb:cc:dd:ee:ff", NAME="net0"
}}

These rules will be applied automatically at boot. To apply the change immediately, do a manual trigger of the udev rule on the {{ic|net}} subsystem:

 # udevadm trigger --verbose --subsystem-match=net --action=add

If you want to run a [[udev#Testing rules before loading|test]] on the changes made, {{ic|udevadm --debug test /sys/class/net/*}} can be of help.

{{Note|
* The priority of {{ic|Name}} is lower than {{ic|NamePolicy}}, so make sure the latter is unset/empty or the name will not be changed.
* The network interface must be down before changing its name. [https://github.com/systemd/systemd/issues/26601]
* To get the MAC address of each card, run {{ic|ip link}}.
* Make sure to use the lower-case MAC address hex values in your udev rules. It does not like upper-case.
}}

If the network card has a dynamic MAC, you can use {{ic|Path}} (which can be checked using {{ic|networkctl status ''interface_name''}}):

{{hc|/etc/systemd/network/10-net1.link|2=
[Match]
Path=pci-0000:01:00.0

[Link]
Name=net1
}}

Or, use a udev rule with {{ic|DEVPATH}}:

{{hc|/etc/udev/rules.d/10-network.rules|2=
SUBSYSTEM=="net", DEVPATH=="/devices/pci*/*1c.0/*/net/*", NAME="net1"
}}

To get the {{ic|DEVPATH}} of all currently-connected devices, see where the symlinks in {{ic|/sys/class/net/}} lead. For example:

{{hc|$ file /sys/class/net/*|
/sys/class/net/enp0s20f0u4u1: symbolic link to ../../devices/pci0000:00/0000:00:14.0/usb2/2-4/2-4.1/2-4.1:1.0/net/enp0s20f0u4u1
/sys/class/net/enp0s31f6:     symbolic link to ../../devices/pci0000:00/0000:00:1f.6/net/enp0s31f6
/sys/class/net/lo:            symbolic link to ../../devices/virtual/net/lo
/sys/class/net/wlp4s0:        symbolic link to ../../devices/pci0000:00/0000:00:1c.6/0000:04:00.0/net/wlp4s0
}}

The device path should match both the new and old device name, since the rule may be executed more than once on bootup. For example, in the given rule, {{ic|"/devices/pci*/*1c.0/*/net/en*"}} would be wrong since it will stop matching once the name is changed to {{ic|net1}}. Only the system-default rule will fire the second time around, causing the name to be changed back.

If you are using a USB network device (e.g. Android phone tethering) that has a dynamic MAC address and you want to be able to use different USB ports, you could use a rule that matched depending on vendor and model ID instead:

{{hc|/etc/systemd/network/20-net2.link|2=
[Match]
Property=ID_VENDOR_ID=12ab ID_MODEL_ID=3cd4

[Link]
Name=net2
}}

or

{{hc|/etc/udev/rules.d/10-network.rules|2=
SUBSYSTEM=="net", ACTION=="add", ATTRS{idVendor}=="12ab", ATTRS{idProduct}=="3cd4", NAME="net2"
}}

{{Note|When choosing the static names '''it should be avoided to use names in the format of "eth''X''" and "wlan''X''"''', because this may lead to race conditions between the kernel and udev during boot. Instead, it is better to use interface names that are not used by the kernel as default, e.g.: {{ic|net0}}, {{ic|net1}}, {{ic|wifi0}}, {{ic|wifi1}}. For further details please see the [https://systemd.io/PREDICTABLE_INTERFACE_NAMES/ systemd] documentation.}}

=== Revert to traditional interface names ===

If you would prefer to retain traditional interface names such as {{ic|eth0}}, [https://systemd.io/PREDICTABLE_INTERFACE_NAMES/ Predictable Network Interface Names] can be disabled by changing the default {{ic|NamePolicy}} for udev's {{ic|net_setup_link}} built-in:

{{hc|/etc/systemd/network/99-default.link.d/traditional-naming.conf|2=
[Link]
NamePolicy=keep kernel
}}

Alternatively, {{ic|net_setup_link}} can be completely disabled by masking the corresponding udev rule:

 # ln -s /dev/null /etc/udev/rules.d/80-net-setup-link.rules

or by adding {{ic|1=net.ifnames=0}} to the [[kernel parameters]].

{{Note|{{man|5|systemd.link}} relies on {{ic|net_setup_link}} to work. Prefer to use the first approach unless you fully understand what you are doing.}}

=== Set device MTU and queue length ===

{{Accuracy|Creating a {{ic|30-mtu.link}} file means that {{ic|99-default.link}} will not get applied.}}

You can change the device [[wikipedia:Maximum transmission unit|MTU]] and queue length by defining manually with a {{man|5|systemd.link}} config. For example:

{{hc|/etc/systemd/network/30-mtu.link|2=
[Match]
Type=wlan

[Link]
MTUBytes=1500
TransmitQueueLength=2000
}}

Or through a udev rule:

{{hc|/etc/udev/rules.d/10-network.rules|2=
ACTION=="add", SUBSYSTEM=="net", KERNEL=="wl*", ATTR{mtu}="1500", ATTR{tx_queue_len}="2000"
}}

{{ic|MTUBytes}}: Using a value larger than 1500 (so called [[Wikipedia:jumbo frame|jumbo frame]]s) can significantly speed up your network transfers. Note that all network interfaces, including switches in the local network, must support the same MTU in order to use jumbo frames. For PPPoE, the MTU should not be larger than 1492. You can also set MTU via {{man|5|systemd.netdev}}.

{{ic|TransmitQueueLength}}: Small value for slower devices with a high latency like modem links and ISDN. High value is recommended for server connected over the high-speed internet connections that perform large data transfers.

== Set the hostname ==

A [[Wikipedia:Hostname|hostname]] is a unique name created to identify a machine on a network, configured in {{ic|/etc/hostname}}—see {{man|5|hostname}} and {{man|7|hostname}} for details. The file can contain the system's domain name, if any. To set the hostname, [[textedit|edit]] {{ic|/etc/hostname}} to include a single line with {{ic|''yourhostname''}}:

{{hc|/etc/hostname|
''yourhostname''
}}

{{Tip|For advice on choosing a hostname, see [[RFC:1178|RFC 1178]].}}

Alternatively, using {{man|1|hostnamectl}}:

 # hostnamectl hostname ''yourhostname''

To temporarily set the hostname (until reboot), use {{man|1|hostname}} from {{Pkg|inetutils}}:

 # hostname ''yourhostname''

To set the "pretty" hostname and other machine metadata, see {{man|5|machine-info}}.

=== Local network hostname resolution ===

To make your machine accessible in your LAN via its hostname you can:

* edit the {{ic|/etc/hosts}} file for every device in your LAN, see {{man|5|hosts}}
* set up a [[DNS server]] to resolve your hostname and make the LAN devices use it (e.g. via [[Router#DNS and DHCP|DHCP]])
* or the easy way: use a [[Wikipedia:Zero-configuration networking|Zero-configuration networking]] service:
** Hostname resolution via Microsoft's [[Wikipedia:NetBIOS#Name service|NetBIOS]]. Provided by [[Samba]] on Linux. It only requires the {{ic|nmb.service}}. Computers running Windows, macOS, or Linux with {{ic|nmb}} running, will be able to find your machine.
** Hostname resolution via [[Wikipedia:Multicast DNS|mDNS]]. Provided by either {{ic|nss_mdns}} with [[Avahi]] (see [[Avahi#Hostname resolution]] for setup details) or [[systemd-resolved]]. Computers running macOS, or Linux with Avahi or systemd-resolved running, will be able to find your machine. The older Win32 API does not support mDNS, which may prevent some older Windows applications from accessing your device.


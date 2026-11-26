=== Guides ===

* [[Simple stateful firewall]]
* [[Router]]

== Logging ==

The {{ic|LOG}} target can be used to log packets that hit a rule. Unlike other targets like {{ic|ACCEPT}} or {{ic|DROP}}, the packet will continue moving through the chain after hitting a {{ic|LOG}} target. This means that in order to enable logging for all dropped packets, you would have to add a duplicate {{ic|LOG}} rule before each {{ic|DROP}} rule. Since this reduces efficiency and makes things less simple, a {{ic|logdrop}} chain can be created instead.

Create the chain with:

 # iptables -N logdrop

And add the following rules to the newly created chain:

 # iptables -A logdrop -m limit --limit 5/m --limit-burst 10 -j LOG
 # iptables -A logdrop -j DROP

Explanation for {{ic|limit}} and {{ic|limit-burst}} options is given [[#Limiting log rate|below]].

Now whenever we want to drop a packet and log this event, we just jump to the {{ic|logdrop}} chain, for example:

 # iptables -A INPUT -m conntrack --ctstate INVALID -j logdrop

=== Limiting log rate ===

The above {{ic|logdrop}} chain uses the limit module to prevent the ''iptables'' log from growing too large or causing needless hard drive writes. Without limiting an erroneously configured service trying to connect, or an attacker, could fill the drive (or at least the {{ic|/var}} partition) by causing writes to the iptables log.

The limit module is called with {{ic|-m limit}}. You can then use {{ic|--limit}} to set an average rate and {{ic|--limit-burst}} to set an initial burst rate. In the {{ic|logdrop}} example above:

 iptables -A logdrop -m limit --limit 5/m --limit-burst 10 -j LOG

appends a rule which will log all packets that pass through it. The first 10 consecutive packets will be logged, and from then on only 5 packets per minute will be logged. The "limit burst" count is reset every time the "limit rate" is not broken, i.e. logging activity returns to normal automatically.

=== Viewing logged packets ===

Logged packets are visible as kernel messages in the [[systemd journal]].

To view all packets that were logged since the machine was last booted:

 # journalctl -k --grep="IN=.*OUT=.*"

=== syslog-ng ===

Assuming you are using [[syslog-ng]], you can control where iptables' log output goes in {{ic|syslog-ng.conf}}. Replace:

 filter f_everything { level(debug..emerg) and not facility(auth, authpriv); };

to

 filter f_everything { level(debug..emerg) and not facility(auth, authpriv) and not filter(f_iptables); };

This will stop logging iptables output to {{ic|/var/log/everything.log}}.

If you also want iptables to log to a different file than {{ic|/var/log/iptables.log}}, you can simply change the file value of destination {{ic|d_iptables}} here (still in {{ic|syslog-ng.conf}}):

 destination d_iptables { file("/var/log/iptables.log"); };

=== ulogd ===

{{Pkg|ulogd}} is a specialized userspace packet logging daemon for netfilter that can replace the default {{ic|LOG}} target.


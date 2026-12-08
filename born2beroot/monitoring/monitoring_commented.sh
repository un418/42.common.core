#! /bin/bash

# path: /usr/local/bin/monitoring.sh (commented version, deploy monitoring.sh)

arch=$(uname -a)

# sort -u, not uniq: uniq only drops ADJACENT duplicates (0,1,0,1 would count 4)
# eq: ... | sort | uniq
p_cpus=$(grep "physical id" /proc/cpuinfo | sort -u | wc -l)
v_cpus=$(grep "processor" /proc/cpuinfo | wc -l)

# memv2 (see below): one awk pass on raw kB values, convert and format only in END.
mem_usage=$(awk '
    $1 == "MemTotal:"     { total = $2 }
    $1 == "MemAvailable:" { avail = $2 }
    END {
        used = total - avail
        printf "%d/%dMB (%.2f%%)", used / 1024, total / 1024, used / total * 100
    }' /proc/meminfo)

# disk_v2 (see below): one df, one awk; filter on the device column ($1), sum, format only in END.
disk_usage=$(df -m | awk '
    $1 ~ /LVMGroup/ { total += $2; used += $3 }
    END { printf "%d/%dGb (%d%%)", used, total / 1024, used / total * 100 }')

# https://man7.org/linux/man-pages/man5/proc_stat.5.html
# cpu: two reads of the 1st line of /proc/stat (always the global "cpu" line), 3s delay (like top).
# idle = idle + iowait ($5 + $6), total = $2..$9 (guest/guest_nice already in user/nice)
# total   = user + nice + system + idle + iowait + irq + softirq + steal  ($2..$9)
# idle = idle + iowait  ($5 + $6)
# usage   = (total - idle) / total

cpu_load=$(awk '
BEGIN {
    getline < "/proc/stat"
    close("/proc/stat")
    idle1 = $5 + $6; total1 = 0
    for (i = 2; i <= 9; i++) total1 += $i

    system("sleep 3")

    getline < "/proc/stat"
    close("/proc/stat")
    idle2 = $5 + $6; total2 = 0
    for (i = 2; i <= 9; i++) total2 += $i

    printf "%.1f%%", (1 - (idle2 - idle1) / (total2 - total1)) * 100
}')

# last boot: btime in /proc/stat = boot time as a Unix timestamp (UTC)
# date -d @ts converts it
last_boot=$(date -d "@$(awk '$1 == "btime" {print $2}' /proc/stat)" "+%Y-%m-%d %H:%M")

# lvm: every device-mapper device has /sys/block/dm-N/dm/uuid,
# prefix "LVM-" = LVM logical volume ("CRYPT-" = LUKS, so /dev/mapper alone is not enough)
# -s: no error if there is no dm-* device (glob left unexpanded) -> "no"
lvm_active=$(grep -qs '^LVM-' /sys/block/dm-*/dm/uuid && echo yes || echo no)
# previous: lvm_active=$(lsblk | grep -q lvm && echo yes || echo no)

# https://www.kernel.org/doc/Documentation/networking/proc_net_tcp.txt
# tcp: count ESTABLISHED sockets (st(ate) = $4 = "01") in IPv4 and IPv6 tables
# `{print n + 0}` to print 0 if no conn
tcp_conn=$(awk '$4 == "01" {n++} END {print n + 0}' /proc/net/tcp /proc/net/tcp6)
# fachist alternative
# tcp_conn=$(ss -tH state established | wc -l)

# users: not in /proc
# but happy to have discovered w command
user_log=$(w --no-header | awk '{print $1}' | sort -u | wc -l)

# assumes a single NIC for simplicity
# IPv4: no simple file in /proc or /sys (only /proc/net/fib_trie, hard to parse)
ip_addr=$(hostname -I | awk '{print $1}')

# MAC: every interface has /sys/class/net/<name>/address
# ethernet names start with "e" (enp0s3, eno1, eth0), skips lo
mac_addr=$(awk '{print $1}' /sys/class/net/e*/address)
# previous: mac_addr=$(ip -br link | awk '$2 == "UP" {print $3}')

# advance jctl command
sudo_cmd=$(journalctl -q _COMM=sudo -g 'COMMAND=' | wc -l)

msg="    #Architecture: $arch
    #Physical CPU: $p_cpus
    #vCPU: $v_cpus
    #Memory Usage: $mem_usage
    #Disk Usage: $disk_usage
    #CPU load: $cpu_load
    #Last boot: $last_boot
    #LVM use: $lvm_active
    #TCP Connections: $tcp_conn ESTABLISHED
    #User log: $user_log
    #Network: IP $ip_addr ($mac_addr)
    #Sudo: $sudo_cmd cmd"

echo "$msg" | wall

# 'wall' skips ssh sessions on debian 13: logind has no tty for them
# https://bugs.debian.org/1087644
# -> loginctl list-sessions to explain the bug
# workaround: echo to each logged-in pts (who), timeout + & so a frozen one can't block the others
# same header as wall, blank lines around so it doesn't stick to the prompt
header="Workaround SSH: Broadcast message from $(id -un)@$(hostname) ($(date '+%a %b %e %T %Y')):"
for t in $(who | awk '$3 ~ /^pts\// {print "/dev/" $3}' | sort -u); do
	MSG="\n$header\n\n$msg\n" T="$t" timeout 2 bash -c 'echo -e "$MSG" > "$T"' 2>/dev/null &
done
wait

# -- logger --
# one file per run in /var/log/monitoring/
log_dir=/var/log/monitoring
mkdir -p "$log_dir"
log_file="$log_dir/monitoring_$(date +%Y%m%d-%H-%M).log"
echo "$msg" > "$log_file"

# -------------------------------------------------------------------------------------------------------- #

# # mem_v1 - bloated -/!\ bash arithmetic is integer only:
# #  - bash $(( )) is integer only: $(( used / total * 100 )) always returned 0
# #    (used < total, truncated to 0 before the * 100)
# #  - so awk was needed just for the calculation and rounding
# mem_v1_total=$(awk '$1 == "MemTotal:" {printf "%d", $2/1024}' /proc/meminfo)
# mem_v1_available=$(awk '$1 == "MemAvailable:" {printf "%d", $2/1024}' /proc/meminfo)
# mem_v1_used=$(( $mem_total - $mem_available ))
# mem_v1_used_percentage=$(( $mem_used / $mem_total * 100)) #  always return 0
# mem_v1_used_percentage=$(awk -v used="$mem_used" -v total="$mem_total" 'BEGIN {printf "%.2f", used / total * 100}')


# # disk_v1 - bloated:
# #   - runs df 3 times for the same output, one awk per value
# #   - grep matches "LVMGroup" anywhere in the line, not only in the device column
# disk_v1_total=$(df -m | grep "LVMGroup" | awk '{disk_t += $2} END {printf("%dGb"), disk_t/1024}')
# disk_v1_usage=$(df -m | grep "LVMGroup" | awk '{disk_u += $3} END {print disk_u}')
# disk_v1_prcnt=$(df -m | grep "LVMGroup" | awk '{disk_t += $2} {disk_u += $3} END {printf("%d"), disk_u/disk_t*100}')
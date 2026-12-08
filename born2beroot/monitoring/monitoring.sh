#! /bin/bash

arch=$(uname -a)

p_cpus=$(grep "physical id" /proc/cpuinfo | sort -u | wc -l)
v_cpus=$(grep "processor" /proc/cpuinfo | wc -l)

mem_usage=$(awk '
    $1 == "MemTotal:"     { total = $2 }
    $1 == "MemAvailable:" { avail = $2 }
    END {
        used = total - avail
        printf "%d/%dMB (%.2f%%)", used / 1024, total / 1024, used / total * 100
    }' /proc/meminfo)

disk_usage=$(df -m | awk '
    $1 ~ /LVMGroup/ { total += $2; used += $3 }
    END { printf "%d/%dGb (%d%%)", used, total / 1024, used / total * 100 }')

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

last_boot=$(date -d "@$(awk '$1 == "btime" {print $2}' /proc/stat)" "+%Y-%m-%d %H:%M")

lvm_active=$(grep -qs '^LVM-' /sys/block/dm-*/dm/uuid && echo yes || echo no)

tcp_conn=$(awk '$4 == "01" {n++} END {print n + 0}' /proc/net/tcp /proc/net/tcp6)

user_log=$(w --no-header | awk '{print $1}' | sort -u | wc -l)

ip_addr=$(hostname -I | awk '{print $1}')

mac_addr=$(awk '{print $1}' /sys/class/net/e*/address)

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

header="Workaround SSH: Broadcast message from $(id -un)@$(hostname) ($(date '+%a %b %e %T %Y')):"
for t in $(who | awk '$3 ~ /^pts\// {print "/dev/" $3}' | sort -u); do
	MSG="\n$header\n\n$msg\n" T="$t" timeout 2 bash -c 'echo -e "$MSG" > "$T"' 2>/dev/null &
done
wait

log_dir=/var/log/monitoring
mkdir -p "$log_dir"
log_file="$log_dir/monitoring_$(date +%Y%m%d-%H-%M).log"
echo "$msg" > "$log_file"

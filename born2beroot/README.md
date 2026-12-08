_This project has been created as part of the 42 curriculum by adaferna._

```
██████╗  ██████╗ ██████╗ ███╗   ██╗    ██████╗     ██████╗ ███████╗    ██████╗  ██████╗  ██████╗ ████████╗
██╔══██╗██╔═══██╗██╔══██╗████╗  ██║    ╚════██╗    ██╔══██╗██╔════╝    ██╔══██╗██╔═══██╗██╔═══██╗╚══██╔══╝
██████╔╝██║   ██║██████╔╝██╔██╗ ██║     █████╔╝    ██████╔╝█████╗      ██████╔╝██║   ██║██║   ██║   ██║
██╔══██╗██║   ██║██╔══██╗██║╚██╗██║    ██╔═══╝     ██╔══██╗██╔══╝      ██╔══██╗██║   ██║██║   ██║   ██║
██████╔╝╚██████╔╝██║  ██║██║ ╚████║    ███████╗    ██████╔╝███████╗    ██║  ██║╚██████╔╝╚██████╔╝   ██║
╚═════╝  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═══╝    ╚══════╝    ╚═════╝ ╚══════╝    ╚═╝  ╚═╝ ╚═════╝  ╚═════╝    ╚═╝
```

## Description

The goal of this project is to set up a minimal and hardened **Linux server** inside a **virtual machine**, following strict rules on partitioning, authentication, privilege escalation and network exposure.

My VM runs **Debian 13 (trixie)** from the netinst image, in **VirtualBox**, with no graphical environment. It provides:

- **Storage**: an encrypted LVM layout (LUKS)
- **Access**: an SSH server on port 4242, behind UFW
- **Policies**: a strict password and sudo policy
- **Monitoring**: a script broadcast to every terminal every 10 minutes
- **Bonus**:
  - a WordPress site (lighttpd + PHP-FPM + MariaDB)
  - Netdata, an enterprise-grade monitoring agent with a web dashboard
- **Extra bonus**: a restriction I set myself. Wherever possible, the monitoring information comes from `/proc` and `/sys`, parsed by the script itself, instead of the Linux tools that do it for us, see [Monitoring](#monitoring)

**Side project (planned)**: the same server rebuilt as cattle on Rocky Linux, with Kickstart and Ansible, see [Choice of operating system](#choice-of-operating-system).

## Instructions

These instructions run the finished VM. To build your own, the [Resources](#resources) are listed in build order.

### Requirements

- VirtualBox on the host, with a VM that uses the `.vdi` disk
- NAT port forwarding (host to guest):

| Service   | Host  | Guest |
| --------- | ----- | ----- |
| SSH       | 2424  | 4242  |
| WordPress | 8080  | 80    |
| Netdata   | 19999 | 19999 |

### Verify the signature

The VM disk is never committed. `signature.txt` holds the SHA-1 of the `.vdi`, computed with the VM powered off:

```bash
# Linux host
sha1sum "<path to VM folder>/<vm>.vdi" | cut -d ' ' -f 1 > signature.txt
```

> [!WARNING]
> Any boot of the disk changes the hash.
> The VM must have no snapshot: evaluate on a copy of the `.vdi`, never on the signed disk.

### Back up the VM

At 42, `goinfre` is fast local storage that can be wiped, `sgoinfre` is persistent. With the VM powered off, copy the whole VM folder:

```bash
rsync -a --info=progress2 --human-readable --sparse ~/goinfre/VMs/B2BR-debian/ ~/sgoinfre/B2BR-debian/
```

- `-a`: keeps permissions and timestamps; run again, it only copies what changed
- `--sparse`: runs of zeros in the `.vdi` are written as holes, which saves space on the destination
- trailing `/` on the source: copies the folder content, not the folder itself

### Boot and log in

1. **Start the VM.** There is no graphical environment: the console asks for the **LUKS passphrase** to unlock `sda5`.
2. **Log in**, on the console or from the host (root login over SSH is refused):

   ```bash
   ssh adaferna@localhost -p 2424
   ```

### Check the services

| Check            | Command                                  | What to expect                                                                |
| ---------------- | ---------------------------------------- | ----------------------------------------------------------------------------- |
| Firewall         | `sudo ufw status verbose`                | active, default deny incoming, `4242` allowed (+ `80`, `19999` for the bonus) |
| SSH              | `sudo systemctl status ssh`              | active (running)                                                              |
| AppArmor         | `sudo aa-status`                         | module loaded                                                                 |
| Disk layout      | `lsblk`                                  | the LVM volumes inside the LUKS container                                     |
| Hostname         | `hostnamectl`                            | `adaferna42`                                                                  |
| Monitoring timer | `systemctl list-timers monitoring.timer` | next and last run                                                             |
| Monitoring logs  | `journalctl -u monitoring.service`       | past runs and errors                                                          |

Stop the monitoring broadcast without touching the script:

```bash
sudo systemctl stop monitoring.timer            # until next boot
sudo systemctl disable --now monitoring.timer   # also at boot
```

## Project description

### Choice of operating system

**Debian, because this project is a pet.**

In the ["pets vs cattle"](https://cloudscaling.com/blog/cloud-computing/the-history-of-pets-vs-cattle/) picture:

- a **pet** is a server built by hand and cared for individually.
- **cattle** are identical servers rebuilt from code and replaced when they fail.

Born2beRoot is one server, configured step by step: a pet, which matches the subject. Debian suits that model: it is documented in depth (Debian Reference, wiki, manpages per release), and its stable release fits a server that must not change under you.

**Side project (planned): the same server as cattle.** I plan to build it as **Infrastructure as Code (IaC)**: a zero-touch install on **Rocky Linux**, run in **UTM** on my Apple Silicon Mac, with Kickstart (the unattended install of the Anaconda installer) for the installation and Ansible for the configuration. Rocky is the natural target because Kickstart is native to Anaconda.

**Plain-language explanation**: [Explore environment deployment](https://learn.microsoft.com/en-us/training/modules/explore-infrastructure-code-configuration-management/2-explore-environment-deployment) (Microsoft Learn), on pets vs cattle and IaC.

|                | Debian: the pet (main project)                                                                                     | Rocky Linux: the cattle (side project, planned)                                                      |
| -------------- | ------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------- |
| Approach       | one server, built and tuned by hand                                                                                | a server described in files, rebuilt on demand                                                       |
| Install        | interactive netinst installer, answered by hand                                                                    | Kickstart: an answer file read by Anaconda, no keystroke                                             |
| Configuration  | by hand, documented in this README                                                                                 | Ansible playbooks (IaC), can be re-run safely                                                        |
| When it breaks | diagnose and repair                                                                                                | rebuild from the files                                                                               |
| Pros           | stable release, documented in depth, simple tools to start with (AppArmor, UFW)                                    | same skills as enterprise servers (RHEL-compatible), 10-year lifecycle, SELinux enforcing by default |
| Cons           | older packages in stable; some third-party software has no package for the newest release (e.g. Netdata on trixie) | SELinux and firewalld are harder to learn and debug                                                  |

**Takeaway**: same server, two philosophies. The pet teaches how each piece works; the cattle version will show it can be reproduced.

### Partitioning

The 20 GiB VDI disk has two layers:

- **`/boot`**: a plain partition, outside the encryption, because GRUB must read the kernel and the initrd before anything is unlocked.
- **Everything else**: one LUKS container holding a single LVM volume group, split into the logical volumes below.

| LV        | Size  | Mount point | Why                                                            |
| --------- | ----- | ----------- | -------------------------------------------------------------- |
| `root`    | 6G    | `/`         | OS and packages (a minimal install needs ~2-3G)                |
| `swap`    | 2G    | `[SWAP]`    | about the size of the VM RAM                                   |
| `home`    | 2G    | `/home`     | few users, no data; a full `/home` cannot fill `/`             |
| `var`     | 3G    | `/var`      | MariaDB data, Netdata database, apt cache                      |
| `srv`     | 2G    | `/srv`      | WordPress files (data served by the system, FHS)               |
| `tmp`     | 1G    | `/tmp`      | temporary files isolated from `/`                              |
| `var-log` | 2G    | `/var/log`  | logs, including sudo I/O logs: runaway logs cannot fill `/var` |
| (free)    | ~2G | none        | left in the VG on purpose, to show `lvextend`                  |

**Why this layout**

- **Separate LVs**: a full log volume does not stop the system, and each LV can be resized or added later without repartitioning.
- **LUKS**: it protects the data at rest. The passphrase is asked at every boot.

### Security policies

#### Password policy

| Rule    | Where                                                            | Value                                                    |
| ------- | ---------------------------------------------------------------- | -------------------------------------------------------- |
| Expiry  | `/etc/login.defs` (new users), `chage` (existing users and root) | `PASS_MAX_DAYS 30`, `PASS_MIN_DAYS 2`, `PASS_WARN_AGE 7` |
| Quality | `libpam-pwquality`, `/etc/security/pwquality.conf`               | see below                                                |

Quality rules in `/etc/security/pwquality.conf`:

| Parameter          | Effect                                                |
| ------------------ | ----------------------------------------------------- |
| `minlen = 10`      | at least 10 characters                                |
| `ucredit = -1`     | at least one uppercase letter                         |
| `lcredit = -1`     | at least one lowercase letter                         |
| `dcredit = -1`     | at least one digit                                    |
| `maxrepeat = 3`    | no more than 3 identical consecutive characters       |
| `usercheck = 1`    | the password cannot contain the user name             |
| `difok = 7`        | at least 7 characters different from the old password |
| `enforce_for_root` | the rules also apply to root                          |

#### sudo

Policy in `/etc/sudoers.d/b2br_policy`:

| Directive                                            | Effect                                                         |
| ---------------------------------------------------- | -------------------------------------------------------------- |
| `passwd_tries=3`                                     | 3 attempts max                                                 |
| `badpass_message="..."`                              | custom message on a wrong password                             |
| `logfile="/var/log/sudo/sudo.log"`                   | every command logged                                           |
| `log_input, log_output`, `iolog_dir="/var/log/sudo"` | full input/output of each session archived                     |
| `requiretty`                                         | sudo refused without a real TTY (`ssh -T host sudo ...` fails) |
| `secure_path="..."`                                  | fixed `PATH` for commands run with sudo                        |

#### SSH

| Directive               | Effect                                     |
| ----------------------- | ------------------------------------------ |
| `Port 4242`             | OpenSSH listens on 4242 only               |
| `PermitRootLogin no`    | root cannot log in over SSH                |
| `X11Forwarding no`      | X11 forwarding disabled                    |
| `Banner /etc/issue.net` | legal notice shown before authentication   |
| `PrintMotd no`          | motd shown once, by PAM (`pam_motd`) only  |

#### Firewall

UFW is enabled at boot, with default policy: deny incoming.

| Port        | Service   | Role                  |
| ----------- | --------- | --------------------- |
| `4242/tcp`  | SSH       | remote administration |
| `80/tcp`    | WordPress | bonus: web site       |
| `19999/tcp` | Netdata   | bonus: dashboard      |

#### AppArmor

- Enabled by default on Debian and running at boot (`aa-status`)

#### Login banners

Not required by the subject.

| File             | Shown by                                    | When                         |
| ---------------- | ------------------------------------------- | ---------------------------- |
| `/etc/issue`     | `agetty`                                    | before login, local console  |
| `/etc/issue.net` | `sshd`                                      | before SSH authentication    |
| `/etc/motd`      | `pam_motd`                                  | after login, console and SSH |

### User management

- **Accounts**: `root` and `adaferna`, both following the password policy (expiry applied with `chage`)
- **Groups**: `adaferna` belongs to `sudo` and `user42` (`addgroup`, `adduser <user> <group>`)
- **New users**: they get the expiry rules from `login.defs` automatically, and the quality rules from PAM at every password change.

#### Why an administration user with sudo

Day-to-day work is done as `adaferna`, an unprivileged user. Administration tasks go through `sudo`: a deliberate privilege escalation, command by command, instead of a permanent root session.

- **Least privilege**: the account only has the rights it needs, and gains more only for the command that requires it.
- **Accountability**: every `sudo` command is logged under the name of the user who ran it (`logfile`, `log_input`, `log_output`). A shared root account cannot give that.
- **Smaller attack surface**: root cannot log in over SSH, so an attacker needs the user account first, then must pass the `sudo` password prompt (3 attempts max).
- **Guardrails**: `requiretty` and a fixed `secure_path` limit how and with which `PATH` commands run with `sudo`.

### Services installed

| Service                                   | Role                                                |
| ----------------------------------------- | --------------------------------------------------- |
| `ssh` (OpenSSH)                           | remote administration on port 4242                  |
| `ufw`                                     | host firewall                                       |
| `apparmor`                                | mandatory access control                            |
| `monitoring.timer` + `monitoring.service` | runs `monitoring.sh` at boot, then every 10 minutes |

**Bonus**

| Service    | Role                                     |
| ---------- | ---------------------------------------- |
| `lighttpd` | web server for WordPress                 |
| `php-fpm`  | runs the PHP code of WordPress (FastCGI) |
| `mariadb`  | WordPress database                       |
| `netdata`  | real-time monitoring dashboard           |

### Monitoring

`monitoring.sh` (in `/usr/local/bin`) broadcasts a system report to every terminal and writes each run to `/var/log/monitoring/`.

**Design choice**: I already had sysadmin experience, so I gave myself two extra constraints:

- **Read the kernel data directly**: wherever possible, take the numbers from `/proc` and `/sys` instead of calling the usual tools. The goal was to understand where `top`, `free` or `netstat` get their values, and to reproduce their behavior.
- **Go deeper into parsing with bash and `awk`**: the raw files have to be parsed by the script itself, so each probe is a small exercise in text processing.

| Metric             | Source                            | Method | Note                                            |
| ------------------ | --------------------------------- | ------ | ----------------------------------------------- |
| CPUs               | `/proc/cpuinfo`                   | parsed | like `lscpu` and `nproc`                        |
| RAM                | `/proc/meminfo`                   | parsed | like `free`                                     |
| CPU load           | `/proc/stat`, 2 samples 3 s apart | parsed | same method as `top`, `vmstat`, `mpstat`        |
| Last boot          | `/proc/stat` (`btime`)            | parsed | like `uptime -s`                                |
| TCP connections    | `/proc/net/tcp`, `/proc/net/tcp6` | parsed | like `netstat -t`                               |
| LVM                | `/sys/block/dm-*/dm/uuid`         | parsed | like `lsblk` (`LVM-` prefix on the device UUID) |
| MAC address        | `/sys/class/net/e*/address`       | parsed | like `ip link`                                  |
| IP                 | `hostname`                        | tool   | possible with `/proc/net/fib_trie`, not done    |
| Architecture       | `uname`                           | tool   | no direct source in `/proc` or `/sys`           |
| Disk               | `df`                              | tool   | no direct source in `/proc` or `/sys`           |
| Logged users       | `w`                               | tool   | no direct source in `/proc` or `/sys`           |
| Sudo count         | `journalctl`                      | tool   | no direct source in `/proc` or `/sys`           |

#### Why a systemd timer and not cron

The subject asks for a report "every 10 minutes from when the server starts".

- **cron**: `*/10 * * * *` fires on the wall clock (xx:00, xx:10...). A VM booted at 14:47 gets its second report at 14:50, 3 minutes later.
- **systemd timer**: it counts from boot, then from the last run.

It also gives me, for free:

- **Retry on failure**: see `Restart=on-failure` below
- **Logs in the journal**: stdout and stderr go to `journalctl -u monitoring.service` instead of the terminals.
- **Easy to stop**: the broadcast stops without touching the script.

Units in `/etc/systemd/system`:

| Unit                 | Directive                                         | Effect                                             |
| -------------------- | ------------------------------------------------- | -------------------------------------------------- |
| `monitoring.timer`   | `OnBootSec=0`                                     | first run at boot                                  |
|                      | `OnUnitActiveSec=10min`                           | then 10 minutes after each run                     |
|                      | `AccuracySec=1s`                                  | fires on time (the default allows 1 minute)        |
| `monitoring.service` | `Type=oneshot`                                    | runs the script once, then exits                   |
|                      | `After=network-online.target`                     | starts once the network is up                      |
|                      | `Restart=on-failure`, `RestartSec=20s`            | retries 20 seconds after a failure                 |
|                      | `StartLimitBurst=5`, `StartLimitIntervalSec=5min` | at most 5 starts in 5 minutes                      |

#### Known bug: `wall` does not reach SSH sessions on Debian 13

Debian bug [#1087644](https://bugs.debian.org/1087644): no TTY associated with SSH login sessions.

- **Problem**: `wall` lists sessions through logind, and on trixie logind records no TTY for SSH sessions, so SSH users never see the broadcast.
- **Workaround**: the script also writes the message to each `/dev/pts/N`.

### Comparisons

Each comparison matches a real choice: the main project runs on Debian, the planned side project on Rocky Linux.

| Topic                          | Main project (Debian, pet) | Side project (Rocky, cattle, planned) | Why                                                                                                |
| ------------------------------ | -------------------------- | ------------------------------------- | -------------------------------------------------------------------------------------------------- |
| OS                             | Debian 13                  | Rocky Linux                           | see [Choice of operating system](#choice-of-operating-system)                                      |
| MAC (mandatory access control) | AppArmor                   | SELinux                               | the default of each distribution                                                                   |
| Firewall                       | UFW                        | firewalld                             | simple rules on Debian, the default on Rocky                                                       |
| Hypervisor                     | VirtualBox                 | UTM                                   | lab machines run Linux x86_64 and the evaluation checks a `.vdi`; my personal Mac is Apple Silicon |

#### Debian vs Rocky Linux

|          | Debian                                   | Rocky Linux                               |
| -------- | ---------------------------------------- | ----------------------------------------- |
| Packages | `.deb`, `apt` / `dpkg`                   | `.rpm`, `dnf` / `rpm`                     |
| Releases | stable every ~2 years, ~5 years with LTS | follows RHEL, ~10 years per major version |
| Defaults | AppArmor, no firewall (UFW added here)   | SELinux, firewalld                        |

#### AppArmor vs SELinux

|                | AppArmor                                 | SELinux                                    |
| -------------- | ---------------------------------------- | ------------------------------------------ |
| Model          | path-based profiles per program          | labels on every file, process and port     |
| Coverage       | only profiled programs are confined      | the whole system is governed by the policy |
| Learning curve | readable profiles, easy to write         | powerful but complex (policies, booleans)  |
| Tools          | `aa-status`, `aa-enforce`, `aa-complain` | `getenforce`, `sestatus`, `semanage`       |

#### UFW vs firewalld

|                  | UFW                                                                 | firewalld                                                                     |
| ---------------- | ------------------------------------------------------------------- | ----------------------------------------------------------------------------- |
| Model            | allow/deny rules per port or service                                | zones (trust levels per interface or source)                                  |
| Backend          | front-end to iptables/nftables                                      | daemon driving nftables (D-Bus API)                                           |
| Open a port      | `ufw allow 4242/tcp`                                                | `firewall-cmd --permanent --zone=public --add-port=4242/tcp`, then `--reload` |
| Configuration    | one set of rules                                                    | runtime and permanent: `--permanent` only applies after `--reload`            |
| Applying changes | rules apply at once; `ufw enable` warns it may disrupt SSH sessions | `--reload` applies the permanent config and keeps active connections          |
| Fit              | single host, simple rule sets                                       | multi-interface servers                                                       |

#### VirtualBox vs UTM

|             | VirtualBox                                   | UTM                                     |
| ----------- | -------------------------------------------- | --------------------------------------- |
| Hosts       | Windows, Linux, macOS                        | macOS and iOS only                      |
| Engine      | own type-2 hypervisor                        | QEMU, or Apple Virtualization.framework |
| Emulation   | virtualization only (guest arch = host arch) | can emulate other architectures (slow)  |
| Disk format | `.vdi` (also `.vmdk`, `.vhd`)                | `.qcow2` inside a `.utm` bundle         |

## Bonus

### Partitions

The layout matches the bonus one (`srv`, `tmp`, `var-log`...), see [Partitioning](#partitioning).

### WordPress

- **Stack**: lighttpd + PHP-FPM (FastCGI, `lighty-enable-mod fastcgi fastcgi-php-fpm`) + MariaDB
- **Database**: local, with a dedicated user and no remote access
- **Files**: document root `/srv/www/wordpress`, owned by `www-data`
- **From the host**: <http://localhost:8080>
- **Why `/srv` and not `/var/www`**: the FHS defines `/srv` as "data served by this system". It also uses the dedicated `srv` LV and keeps the site apart from `/var` (MariaDB, apt cache).
- **No `mariadb-secure-installation`**: Debian's MariaDB is secure by default (root via unix socket, no anonymous users), see `README.Debian` of `mariadb-server`.

### Netdata (free-choice service)

- **What**: real-time monitoring with a web dashboard, see the official site [netdata.cloud](https://www.netdata.cloud/)
- **From the host**: <http://localhost:19999>
- **Why Netdata**: I like this tool. It taught me a lot about system monitoring, and I wanted to share it with the 42 students who evaluate me during the defense.
- **Complement to `monitoring.sh`**: the script only gives a snapshot every 10 minutes. Netdata shows the same metrics (CPU, RAM, disk, LVM, network, logged users, journal) per second, with history and alerts.
- **Install**: Debian 13 has no `netdata` package, so it comes from Netdata's official repository (kickstart script, stable channel, no auto-updates).

## Resources

The links follow the order of the build. Each step starts with the official documentation.

### 1. Before you start

- [VirtualBox User Manual](https://www.virtualbox.org/manual/)
- [Debian netinst images](https://www.debian.org/distrib/netinst)
- [sha1sum(1)](https://manpages.debian.org/trixie/coreutils/sha1sum.1.en.html): the signature of the `.vdi`, see [Verify the signature](#verify-the-signature)
- [Born2beRoot GitBook](https://noreply.gitbook.io/born2beroot/installing-the-virtual-machine/virtual-machine-iso): a step-by-step guide, used as a checklist next to the official docs

### 2. Installation, partitioning and encryption

- [Debian Installation Guide](https://www.debian.org/releases/stable/installmanual), in particular [partitioning](https://www.debian.org/releases/stable/amd64/ch06s03.en.html#di-partition)
- Debian wiki: [DebianInstaller](https://wiki.debian.org/DebianInstaller), [Cryptsetup](https://wiki.debian.org/Cryptsetup), [LVM](https://wiki.debian.org/LVM)
- Manpages: [cryptsetup(8)](https://manpages.debian.org/trixie/cryptsetup-bin/cryptsetup.8.en.html), [lvm(8)](https://manpages.debian.org/trixie/lvm2/lvm.8.en.html)
- [Filesystem Hierarchy Standard 3.0](https://refspecs.linuxfoundation.org/FHS_3.0/fhs/index.html): which directory for what, and why `/srv` for WordPress

### 3. SSH and firewall

- Debian wiki: [SSH](https://wiki.debian.org/SSH), [Uncomplicated Firewall (ufw)](https://wiki.debian.org/Uncomplicated%20Firewall%20%28ufw%29)
- Manpages: [sshd_config(5)](https://manpages.debian.org/trixie/openssh-server/sshd_config.5.en.html), [ufw(8)](https://manpages.debian.org/trixie/ufw/ufw.8.en.html)

### 4. Users, groups and hostname

- [Debian Reference, ch. 4 Authentication and access controls](https://www.debian.org/doc/manuals/debian-reference/ch04.en.html)
- Debian wiki: [Hostname](https://wiki.debian.org/Hostname#In_Debian)
- Manpages: [adduser(8)](https://manpages.debian.org/trixie/adduser/adduser.8.en.html), [hostnamectl(1)](https://manpages.debian.org/trixie/systemd/hostnamectl.1.en.html)

### 5. Password policy

- Manpages: [login.defs(5)](https://manpages.debian.org/trixie/login.defs/login.defs.5.en.html), [chage(1)](https://manpages.debian.org/trixie/passwd/chage.1.en.html), [pam_pwquality(8)](https://manpages.debian.org/trixie/libpam-pwquality/pam_pwquality.8.en.html), [pwquality.conf(5)](https://manpages.debian.org/trixie/libpwquality-common/pwquality.conf.5.en.html)
- [Debian Reference, stricter password rules](https://www.debian.org/doc/manuals/debian-reference/ch04.en.html#_stricter_password_rule)

### 6. sudo

- Debian wiki: [sudo](https://wiki.debian.org/sudo)
- Manpages: [sudoers(5)](https://manpages.debian.org/trixie/sudo/sudoers.5.en.html), [visudo(8)](https://manpages.debian.org/trixie/sudo/visudo.8.en.html), and the [official sudo documentation](https://www.sudo.ws/docs/man/sudoers.man/)

### 7. AppArmor

- Debian wiki: [AppArmor](https://wiki.debian.org/AppArmor), [AppArmor/HowToUse](https://wiki.debian.org/AppArmor/HowToUse), [SELinux](https://wiki.debian.org/SELinux) (for the comparison)
- Manpage: [aa-status(8)](https://manpages.debian.org/trixie/apparmor/aa-status.8.en.html)

### 8. `monitoring.sh`

**Where the numbers live (`/proc` and `/sys`)**

- [proc(5)](https://manpages.debian.org/trixie/manpages/proc.5.en.html): the overview of `/proc`
- [proc_cpuinfo(5)](https://manpages.debian.org/trixie/manpages/proc_cpuinfo.5.en.html), [proc_meminfo(5)](https://manpages.debian.org/trixie/manpages/proc_meminfo.5.en.html), [proc_stat(5)](https://manpages.debian.org/trixie/manpages/proc_stat.5.en.html), [proc_uptime(5)](https://manpages.debian.org/trixie/manpages/proc_uptime.5.en.html)
- [/proc/net/tcp](https://docs.kernel.org/networking/proc_net_tcp.html): the TCP table and its states
- [The /proc filesystem](https://docs.kernel.org/filesystems/proc.html) and [sysfs rules](https://docs.kernel.org/admin-guide/sysfs-rules.html) (kernel documentation)

**Parsing**

- [GNU Awk User's Guide](https://www.gnu.org/software/gawk/manual/gawk.html)
- [Bash Reference Manual](https://www.gnu.org/software/bash/manual/bash.html)

**Scheduling and broadcast**

- Manpages: [systemd.timer(5)](https://manpages.debian.org/trixie/systemd/systemd.timer.5.en.html), [systemd.service(5)](https://manpages.debian.org/trixie/systemd/systemd.service.5.en.html), [systemd.unit(5)](https://manpages.debian.org/trixie/systemd/systemd.unit.5.en.html) (start limits), [systemd.time(7)](https://manpages.debian.org/trixie/systemd/systemd.time.7.en.html), [journalctl(1)](https://manpages.debian.org/trixie/systemd/journalctl.1.en.html)
- Manpages: [wall(1)](https://manpages.debian.org/trixie/bsdutils/wall.1.en.html), [tty(4)](https://manpages.debian.org/trixie/manpages/tty.4.en.html), [pty(7)](https://manpages.debian.org/trixie/manpages/pty.7.en.html)
- [Debian bug #1087644](https://bugs.debian.org/1087644): no tty associated with SSH login sessions, the reason behind the `wall` workaround

### 9. Bonus: WordPress

- Debian wiki: [Lighttpd](https://wiki.debian.org/Lighttpd), [PHP](https://wiki.debian.org/PHP), [MariaDB](https://wiki.debian.org/MariaDB), [WordPress](https://wiki.debian.org/WordPress)
- [lighttpd documentation](https://redmine.lighttpd.net/projects/lighttpd/wiki) and [mod_fastcgi](https://redmine.lighttpd.net/projects/lighttpd/wiki/Docs_ModFastCGI)
- [PHP-FPM](https://www.php.net/manual/en/install.fpm.php)
- [MariaDB documentation](https://mariadb.com/docs/server) and [mariadb-secure-installation](https://mariadb.com/docs/server/clients-and-utilities/deployment-tools/mariadb-secure-installation)
- WordPress: [how to install](https://developer.wordpress.org/advanced-administration/before-install/howto-install/), [creating the database](https://developer.wordpress.org/advanced-administration/before-install/creating-database/), [wp-config.php](https://developer.wordpress.org/advanced-administration/wordpress/wp-config/)

### 10. Bonus: Netdata

- [Netdata documentation](https://learn.netdata.cloud/): [install on Linux](https://learn.netdata.cloud/docs/netdata-agent/installation/linux), [configuration](https://learn.netdata.cloud/docs/netdata-agent/configuration)

### 11. Concepts and comparisons

- [The History of Pets vs Cattle and How to Use the Analogy Properly](https://cloudscaling.com/blog/cloud-computing/the-history-of-pets-vs-cattle/)
- [Explore environment deployment](https://learn.microsoft.com/en-us/training/modules/explore-infrastructure-code-configuration-management/2-explore-environment-deployment) (Microsoft Learn): pets vs cattle and IaC, in plain language
- [Debian Reference, apt vs aptitude](https://www.debian.org/doc/manuals/debian-reference/ch02.en.html#_literal_apt_literal_vs_literal_apt_get_literal_literal_apt_cache_literal_vs_literal_aptitude_literal)
- [firewall-cmd(1)](https://dyn.manpages.debian.org/testing/firewalld/firewall-cmd.1.en.html) and [Reload firewalld](https://firewalld.org/documentation/howto/reload-firewalld): `--reload` vs `--complete-reload`

### AI Usage

Claude (Anthropic) was used during this project for:

- **Learning mentor**: explaining concepts and answering my questions while I built the VM
- **Clarifying concepts**: LUKS and LVM, PAM, sudoers, systemd units and timers, TTY vs PTY
- **Digging into a Debian bug**: investigating [Debian bug #1087644](https://bugs.debian.org/1087644) (no TTY for SSH sessions), the reason behind the `wall` workaround
- **Memos**: drafting short refreshers on each topic, always checked against the manpages and the Debian docs listed above
- **This README**: structure and English

**How I work with AI**:
- It gives access to a large amount of knowledge, with very technical details, very quickly.
- I know I will probably forget half of it just as fast.
- That is why I also use it to write memos in my Obsidian notes, so I can find this knowledge again later.
- The memos are in the [`_docs` folder of my Common Core repository](https://github.com/un418/42.common.core/tree/master/_docs) (branch `master`).

Every command run on the VM was typed and checked by me.

# My linux configurations (or Dotfiles)

These are used on Mint XFCE 19.1, Ubuntu and Cygwin.

These are settings for bash, vim, etc.

To debug any ShellScript, just add `set -x` after the shell bang: https://stackoverflow.com/questions/36273665/what-does-set-x-do

- [My linux configurations (or Dotfiles)](#my-linux-configurations-or-dotfiles)
    - [To install them](#to-install-them)
    - [Install AI skills](#install-ai-skills)
    - [Python scripts environment](#python-scripts-environment)
      - [Install Poetry (if not already installed)](#install-poetry-if-not-already-installed)
      - [Create the virtual environment](#create-the-virtual-environment)
      - [Add a new dependency](#add-a-new-dependency)
      - [Update dependencies](#update-dependencies)
      - [Mattermost notification tray](#mattermost-notification-tray)
      - [Codex session statistics](#codex-session-statistics)
      - [Automatic GitLab MR review](#automatic-gitlab-mr-review)
        - [Desktop alerts for monitor failures](#desktop-alerts-for-monitor-failures)
    - [Build and install Codex from the fork](#build-and-install-codex-from-the-fork)
    - [Shared GitLab MCP](#shared-gitlab-mcp)
    - [Mattermost MCP](#mattermost-mcp)
    - [Codex VS Code history patch](#codex-vs-code-history-patch)
    - [Codex VS Code first-run patch](#codex-vs-code-first-run-patch)
    - [Codex VS Code empty-tab header patch](#codex-vs-code-empty-tab-header-patch)
    - [Codex Linux desktop sidebar patch](#codex-linux-desktop-sidebar-patch)
    - [Codex Linux desktop Markdown preview patch](#codex-linux-desktop-markdown-preview-patch)
    - [Codex Linux desktop side-conversation subagent patch](#codex-linux-desktop-side-conversation-subagent-patch)
    - [Repository tests](#repository-tests)
      - [Shared skill tests](#shared-skill-tests)
    - [Update the repository with an isolated pull](#update-the-repository-with-an-isolated-pull)
      - [Recover an interrupted isolated pull](#recover-an-interrupted-isolated-pull)
    - [Install XFCE from sources](#install-xfce-from-sources)
    - [Hide the Xfce unread notification badge](#hide-the-xfce-unread-notification-badge)
    - [Vim style cheat](#vim-style-cheat)
    - [Local service dashboards](#local-service-dashboards)
      - [Desktop alerts for local service outages](#desktop-alerts-for-local-service-outages)
    - [Historical performance monitoring](#historical-performance-monitoring)
      - [Desktop disk-space notifications](#desktop-disk-space-notifications)
      - [Host swap and thrashing notifications](#host-swap-and-thrashing-notifications)
      - [Install or update the collectors](#install-or-update-the-collectors)
      - [Apply the monitoring configuration](#apply-the-monitoring-configuration)
      - [Investigate a slow period](#investigate-a-slow-period)
      - [Automatic incident capture](#automatic-incident-capture)
      - [Check health, storage and recovery](#check-health-storage-and-recovery)
      - [Check the NVMe SSD health](#check-the-nvme-ssd-health)
      - [Remove the monitoring setup](#remove-the-monitoring-setup)
    - [Fix system crash](#fix-system-crash)
      - [Core dump capture and filtering](#core-dump-capture-and-filtering)
      - [Core dump alerts](#core-dump-alerts)
      - [Core dump exclusions](#core-dump-exclusions)
      - [Restore GNOME Keyring SSH after a crash](#restore-gnome-keyring-ssh-after-a-crash)
      - [Rebuild GNOME Keyring and GCR repairs](#rebuild-gnome-keyring-and-gcr-repairs)
      - [Manual XFCE recovery](#manual-xfce-recovery)
      - [Prevent panel layout resets at login](#prevent-panel-layout-resets-at-login)
      - [Shared XFWM launcher](#shared-xfwm-launcher)
      - [Recover VS Code from a stuck Crashpad handler](#recover-vs-code-from-a-stuck-crashpad-handler)
      - [Increase the VS Code GPU watchdog timeout](#increase-the-vs-code-gpu-watchdog-timeout)
      - [Recover Chrome from a stuck Crashpad handler](#recover-chrome-from-a-stuck-crashpad-handler)
      - [Increase the Chrome GPU watchdog timeout](#increase-the-chrome-gpu-watchdog-timeout)
      - [Prevent memory-exhaustion lockups with earlyoom](#prevent-memory-exhaustion-lockups-with-earlyoom)
      - [Fix Skype Crash](#fix-skype-crash)
    - [Limit Docker storage growth](#limit-docker-storage-growth)
    - [To list all programs using a given port](#to-list-all-programs-using-a-given-port)
    - [Install Sublime Text](#install-sublime-text)
    - [Enable hibernation](#enable-hibernation)
      - [Ubuntu 20.04 (with encrypted root partition and swap file)](#ubuntu-2004-with-encrypted-root-partition-and-swap-file)
    - [Disable Suspention/Hibernation Wake Up](#disable-suspentionhibernation-wake-up)
    - [Disable systemctl power options](#disable-systemctl-power-options)
    - [Disable suspend on lock screen](#disable-suspend-on-lock-screen)
    - [Turn builtin monitor on/off](#turn-builtin-monitor-onoff)
    - [Extension Swap Partition/File](#extension-swap-partitionfile)
    - [Screenkey/peek recorder](#screenkeypeek-recorder)
    - [ksuperkey](#ksuperkey)
    - [Disable auto update pop up](#disable-auto-update-pop-up)
    - [Disable pmproxy eating 100% CPU](#disable-pmproxy-eating-100-cpu)
    - [Restart audio interface](#restart-audio-interface)
    - [Ksysguard \& others](#ksysguard--others)
    - [chroot](#chroot)
    - [Optionally install KDE](#optionally-install-kde)
    - [Hide user account from login screen](#hide-user-account-from-login-screen)
    - [Fix teamviewer not opening anymore](#fix-teamviewer-not-opening-anymore)
      - [Use XPresent for XFCE black screens](#use-xpresent-for-xfce-black-screens)
      - [Restart TeamViewer when its graphical session becomes stale](#restart-teamviewer-when-its-graphical-session-becomes-stale)
      - [Restart TeamViewer daily](#restart-teamviewer-daily)
    - [Fix networking not connecting (after coming out from system sleep)](#fix-networking-not-connecting-after-coming-out-from-system-sleep)
    - [Install remmina from snap](#install-remmina-from-snap)
    - [Install wine \& others](#install-wine--others)
    - [Configure Second Monitor](#configure-second-monitor)
    - [Disable line wrap](#disable-line-wrap)
    - [Tilix settings](#tilix-settings)
    - [Remove Default XFCE 4 Keybinds](#remove-default-xfce-4-keybinds)
    - [Create Default Keybinds](#create-default-keybinds)
    - [Linux system information](#linux-system-information)

* The table of contents used on this Markdown was generated by:
  1. `git clone https://github.com/evandroforks/markdown-toc`
  1. `cd markdown-toc`
  1. `npm -g install`
  1. `cd ../this-repository-root`
  1. `markdown-toc README.MD`


### To install them

1. First backup your settings, only then, clone this repository using this command:
   ```
   git clone --recursive https://github.com/evandrocoan/MyLinuxSettings.git ~/Downloads/MyLinuxSettings
   ```

   And move them to your main's user folder replacing your own settings:
   ```
   rsync -r -t -v -s ~/Downloads/MyLinuxSettings/ ~/
   ```

1. Add yourself admin and sudo groups, for special privileges:
   1. `sudo usermod -a -G adm yourusername` (to view system logs, etc)
   1. `sudo usermod -a -G sudo yourusername`
   1. Use `journalctl -o short-precise -k -b -1 -p 4` to view system logs errors (-p 4). It also use colors, so it is better than directly opening `/var/log/syslog`.
   1. https://unix.stackexchange.com/questions/181067/how-to-read-dmesg-from-previous-session-dmesg-0

1. Use native core files in `/root/coredumps/`; see [Core dump alerts](#core-dump-alerts)
   for capture checks and recurring desktop notifications.

1. Disable `Ctrl+Space` keybind to disable input!
   1. `gsettings set org.freedesktop.ibus.general.hotkey triggers []`
   1. https://askubuntu.com/questions/243639/ctrlspace-has-been-bound-to-invoke-some-input-method-and-does-not-work-in-ema

1. Enable the `.gitignore_global` file with:
   1. **`git config --global core.excludesfile ~/.gitignore_global`**
   1. https://stackoverflow.com/questions/7335420/global-git-ignore

1. Fix `~/.ssh/config` permissions:
   1. `chmod 755 ~/.ssh`
     1. Fix not accepting ssh connections with authorized_keys
     1. https://unix.stackexchange.com/questions/36540/why-am-i-still-getting-a-password-prompt-with-ssh-with-public-key-authentication
   1. `chmod 600 ~/.ssh/config`
   1. https://serverfault.com/questions/253313/ssh-returns-bad-owner-or-permissions-on-ssh-config

1. Fix ssh cleaning up terminal output:
   1. `vim /etc/bash.bash_logout`
     ```bash
     if [ "$SHLVL" = 1 ]; then
         [ -x /usr/bin/clear ] && /usr/bin/clear
     fi
     ```
   1. https://superuser.com/questions/186037/how-to-prevent-clearing-of-terminal-output-when-i-exit-an-ssh-session

1. To detach any ssh anytime just press `Enter + ~~ + .` (press `~` twice to input a single `~`)

1. To reset `terminator` terminal press `Ctrl+Shift+G` (it will fix `tmux` messing with input move after losing the `ssh` connection into a `tmux` session)
   ```
   git clone https://github.com/evandroforks/tmux-better-mouse-mode ~/scripts/tmux-better-mouse-mode/
   git clone https://github.com/evandroforks/tmux-sensible ~/scripts/tmux-sensible/
   git clone https://github.com/evandroforks/tmux-resurrect ~/scripts/tmux-resurrect/
   ```
1. To install tmux on Windows (msys2) use: https://github.com/Alexpux/MSYS2-pacman/issues/50#issuecomment-602141995 - Manually Install Pacman Binaries
   1. To disable daylight saving on Msys2 or Debian: `ln -s /usr/share/zoneinfo/Etc/GMT-1 /etc/localtime -f` or `TZ=Etc/GMT+3 date`

1. Configuring tigervnc (for RDP)
   1. https://serverspace.io/support/help/install-tigervnc-server-on-centos-8/
      1. `yum install tigervnc-server`
      1. `sudo vim /etc/tigervnc/vncserver.users`, `:2=yourusername` for access on port 5902, using Remmina VNC plugin (not RDP)
      1. `sudo vim /etc/tigervnc/vncserver-config-defaults`, `session=plasma` (see the `.desktop` files on ` /usr/share/xsessions` for the session names)
      1. `vncpasswd` after logging in as `yourusername`, to set the VNC password
      1. `sudo systemctl enable --now vncserver@:2`, to enable the `systemd` service for the user `yourusername` on port `2=5902`
   1. https://tigervnc.org/
   1. https://wiki.archlinux.org/title/TigerVNC
   1. https://stackoverflow.com/questions/15816/changing-the-resolution-of-a-vnc-session-in-linux#:~:text=In%20TigerVNC%2C%20when%20you%20are,the%20one%20that%20you%20like.
   1. To add a custom resolution to the remotE machine running VNC server:
      1. `cvt 1680 1000`
         ```
         $ cvt 1680 1000
         # 1680x1000 59.89 Hz (CVT) hsync: 62.17 kHz; pclk: 139.25 MHz
         Modeline "1680x1000_60.00"  139.25  1680 1784 1960 2240  1000 1003 1013 1038 -hsync +vsync
         ```
      1. `xrandr --newmode "1680x1000_60.00"  139.25  1680 1784 1960 2240  1000 1003 1013 1038 -hsync +vsync`
      1. `xrandr --addmode VNC-0 "1680x1000_60.00"` (`xrandr --addmode DP-1 "1680x1000_60.00"`)
      1. https://www.tecmint.com/set-display-screen-resolution-in-ubuntu/
   1. Fix anydesk on Linux (by disabling Wayland and using Xorg), `sudo vim /etc/gdm/custom.conf`
      ```
      # GDM configuration storage

      [daemon]
      # Uncoment the line below to force the login screen to use Xorg
      WaylandEnable=false
      #AutomaticLoginEnable=true
      #AutomaticLogin=afonso
      ```
      1. `vim /etc/sddm.conf`
      1. `vim /etc/sddm.conf.d/autologin.conf`
      1. https://wiki.archlinux.org/title/SDDM
      1. https://askubuntu.com/questions/1131921/anydesk-remote-server-display-not-supported-e-g-wayland

1. After installing, reload the `XFCE` components, so the settings does not get overridden.

   This should reload the `XFCE` panel components:
   ```
   # https://www.makeuseof.com/tag/refresh-linux-desktop-without-rebooting/
   xfce4-panel -r && xfwm4 --replace &
   ```

   For other components, research how it could be done, or just install the settings by using another
   user account or desktop environment as KDE Plasma, Mate, Cinnamon, etc.

1. Set your Android WIFI as a metered connection:
   1. `iwgetid` to list WIFI/wireless connection SSID
   1. `nmcli -f connection.metered connection show YOUR_WIFI_SSID`
   1. `nmcli connection modify YOUR_WIFI_SSID connection.metered yes`
   1. https://askubuntu.com/questions/711949/set-wifi-as-metered-connection

1. `sudo apt-get install anacron && sudo vim /etc/anacrontab`
   ```sh
   # the maximal random minutes delay added to the base delay of the jobs
   RANDOM_DELAY=45

   # the jobs will be started during the following hours only
   START_HOURS_RANGE=3-22

   # These replace cron's entries
   # period in days    delay in minutes    job-identifier  command
   1                   5                   cron.daily      run-parts --report /etc/cron.daily
   7                   10                  cron.weekly     run-parts --report /etc/cron.weekly
   @monthly            15                  cron.monthly    run-parts --report /etc/cron.monthly
   1                   1                   kill-twinkle    killall -9 twinkle
   1                   1                   kill-jami       killall -9 jami-gnome
   1                   1                   disable-lid-events /bin/bash /home/yourusername/scripts/wakeup-events.sh
   1                   1                   fixmonitorcolors sleep 50 && /bin/bash /home/yourusername/.xprofile

   # https://bigint.wordpress.com/2016/08/10/xfce-panel-hiding-maximized-window-title/
   # https://forum.xfce.org/viewtopic.php?id=10836 - change xfwm4-settings through command line
   # https://stackoverflow.com/questions/14612371/how-do-i-run-multiple-background-commands-in-bash-in-a-single-line
   1                   1                   restart-xfwm4   sudo -u yourusername xfwm4 --replace & sleep 3 && xfconf-query -c xfwm4 -p /general/titleless_maximize -s false && sleep 2 && xfconf-query -c xfwm4 -p /general/titleless_maximize -s true
   ```
   1. https://www.thegeekdiary.com/centos-rhel-anacron-basics-what-is-anacron-and-how-to-configure-it/
   1. https://linux.die.net/man/5/anacrontab
   1. https://unix.stackexchange.com/questions/18151/how-to-follow-links-in-linux-man-pages
   1. https://askubuntu.com/questions/761658/manually-run-an-anacron-job
   1. https://www.certdepot.net/rhel7-how-get-started-anacron/
   1. https://serverfault.com/questions/52335/job-scheduling-using-crontab-what-will-happen-when-computer-is-shutdown-during
1. ~Create crontab scrip `crontab -e`~: Not used because crontab throws `Cannot autolaunch D-Bus without X11 $DISPLAY`
   ```bash
   0 * * * * bash -l /home/yourusername/scripts/check_ci

   # * * * * * command-to-execute
   # - - - - -
   # | | | | |
   # | | | | +--- Day of the week (0-7) (Sunday is both 0 and 7)
   # | | | +----- Month (1 - 12)
   # | | +------- Day of the month (1 - 31)
   # | +--------- Hour (0 - 23)
   # +----------- Minute (0 - 59)
   ```
1. Configure [`./scripts/check_ci`](./scripts/check_ci)
   1. Use the Poetry environment in `scripts/.venv` and configure the sibling `scripts/.env`:
      `CHECK_CI_HOSTS="runner-a runner-b"` (whitespace-separated IPs or SSH aliases).
      Keep this file local; it is ignored by Git.
   1. Each destination must support non-interactive `ssh <destination> true` with an already
      trusted host key. Run `./scripts/check_ci` to check manually. Failures and timeouts trigger
      desktop notifications and a nonzero exit status. This checks SSH access, not flow job state.
   1. Create a `systemd --user` service, which can access dbus and the DISPLAY:
   1. `cp -rv ./scripts/install/* ~/.config/`
   1. `systemctl --user daemon-reload`
   1. `systemctl --user enable check_ci.service`
   1. `systemctl --user start check_ci.service`
   1. `journalctl --user -u check_ci.service -f`
1. Configure [`./scripts/check_clock_punches_playwright.py`](./scripts/check_clock_punches_playwright.py)
   1. Create a `systemd --user` service, which can access dbus and the DISPLAY:
   1. `cp -rv ./scripts/install/* ~/.config/`
   1. `systemctl --user daemon-reload`
   1. `systemctl --user enable check_clock_punches_playwright.service`
   1. `systemctl --user start check_clock_punches_playwright.service`
   1. `journalctl --user -u check_clock_punches_playwright.service -f`
1. Configure service **`supervise_clock_punches_playwright.service`**:
   1. Create a `systemd --user` service, which can access dbus and the DISPLAY:
   1. `cp -rv ./scripts/install/* ~/.config/`
   1. `systemctl --user daemon-reload`
   1. `systemctl --user enable supervise_clock_punches_playwright.service`
   1. `systemctl --user start supervise_clock_punches_playwright.service`
   1. `journalctl --user -u supervise_clock_punches_playwright.service -f`
1. Configure [`./scripts/hypervisor_clock_punches_playwright.py`](./scripts/hypervisor_clock_punches_playwright.py)
   1. Create a `systemd --user` service, which can access dbus and the DISPLAY:
   1. `cp -rv ./scripts/install/* ~/.config/`
   1. `systemctl --user daemon-reload`
   1. `systemctl --user enable hypervisor_clock_punches_playwright.service`
   1. `systemctl --user start hypervisor_clock_punches_playwright.service`
   1. `journalctl --user -u hypervisor_clock_punches_playwright.service -f`
1. Configure ps aux monitoring:
   For the current installation, use [historical performance monitoring](#historical-performance-monitoring).
   The following collectd and ps-aux notes describe the older alternative.
   1. Configure collectd monitoring
      https://richard.downer.tech/2017/10/collectd-and-rrdtool/
      ```
      <Plugin rrdtool>
         DataDir "/var/lib/collectd/rrd"
         CreateFilesAsync false
         CacheTimeout 120
         CacheFlush   900
         WritesPerSecond 50

         # The default settings are optimised for plotting time-series graphs over pre-fixed
         # time period, but are not very helpful for simply asking "what is my average memory
         # usage for the last hour?", so we define some new ones.

         # The first one is an anomaly, as it seems that the rrd plugin enforces some
         # minimums. The result is a time-series 200 hours long with a granularity of 10s.
         RRATimeSpan 3600
         # This defines a time-series 20 hours long with a granularity of 1 minute.
         RRATimeSpan 72000
         # This defines a time-series 50 days long with a granularity of 1 hour.
         RRATimeSpan 4320000
      </Plugin>
      ```
   1. ~`sudo vim /etc/systemd/system/monitor-ps-aux.service` (with contents of [./scripts/monitor-ps-aux.sh](./scripts/monitor-ps-aux.sh))~
   1. ~`sudo systemctl daemon-reload`~
   1. ~`sudo systemctl enable monitor-ps-aux.service`~
   1. ~`sudo systemctl start monitor-ps-aux.service`~
   1. ~`sudo systemctl status monitor-ps-aux.service`~
1. Disable avahi-daemon missing up DHCP configuration:
   1. `sudo systemctl stop avahi-daemon.socket`
   1. `sudo systemctl disable avahi-daemon.socket`
   1. `sudo systemctl mask avahi-daemon.socket`
   1. `sudo systemctl stop avahi-daemon.service`
   1. `sudo systemctl disable avahi-daemon.service`
   1. `sudo systemctl mask avahi-daemon.service`
   1. https://ubuntuforums.org/showthread.php?t=2425530 How to stop avahi-daemon?
   1. https://askubuntu.com/questions/205937/how-can-i-disable-avahi-daemon
1. `sudo npm install -g --prefix /usr/local opencommit@3.3.10`
   ```
   /usr/local/lib/node_modules/opencommit
   --- a/out/cli.cjs
   +++ b/out/cli.cjs
   @@ -85263,7 +85263,7 @@
    var config4 = getConfig();
    var translation3 = i18n[config4.OCO_LANGUAGE || "en"];
   -var IDENTITY = "You are to act as an author of a commit message in git.";
   +var IDENTITY = "You are to act as an expert software engineer and author of a git commit message. Before writing the commit message, deeply analyze the context of the changes: understand what problem is being solved, identify any architectural decisions or structural changes, and reason about why those changes matter to the project.";
    var GITMOJI_HELP = `Use GitMoji convention to preface the commit. Here are some help to choose the right emoji (emoji, description):
   @@ -85339,7 +85339,7 @@ var FULL_GITMOJI_SPEC = `${GITMOJI_HELP}
    \u{1F9BA}, Add or update code related to validation.`;
   -var CONVENTIONAL_COMMIT_KEYWORDS = "Do not preface the commit with anything, except for the conventional commit keywords: fix, feat, build, chore, ci, docs, style, refactor, perf, test.";
   +var CONVENTIONAL_COMMIT_KEYWORDS = "Do not preface the commit title with any conventional commit keywords (no fix:, feat:, chore:, build:, etc.). Write a plain, professional title that clearly describes the change in natural language.";
    var getCommitConvention = (fullGitMojiSpec) => fullGitMojiSpec ? FULL_GITMOJI_SPEC : config4.OCO_EMOJI ? GITMOJI_HELP : CONVENTIONAL_COMMIT_KEYWORDS;
   @@ -85353,18 +85353,20 @@ var INIT_MAIN_PROMPT2 = (language, fullGitMojiSpec, context) => {
   -    const commitConvention = fullGitMojiSpec ? "GitMoji specification" : "Conventional Commit Convention";
   -    const missionStatement = `${IDENTITY} Your mission is to create clean and comprehensive commit messages as per the ${commitConvention} and explain WHAT were the changes and mainly WHY the changes were done.`;
   +    const commitConvention = fullGitMojiSpec ? "GitMoji specification" : "plain professional text";
   +    const missionStatement = `${IDENTITY} Your mission is to create a professional git commit message that explains WHAT changed and, more importantly, WHY it changed. To do this: (1) analyze the full context of the diff to understand the intent behind the changes; (2) identify any architectural decisions, design patterns, or structural shifts; (3) reason about the impact and motivation of the changes before writing a single word.`;
        const diffInstruction = "I'll send you an output of 'git diff --staged' command, and you are to convert it into a commit message.";
        const conventionGuidelines = getCommitConvention(fullGitMojiSpec);
   +    const formatGuidelines = `Write the commit message as plain text with no code block or markdown formatting. The title (first line) must be a concise, natural language summary with no conventional commit prefixes. Leave a blank line after the title, then write a body that explains the architectural context, the reasoning behind the changes, and why they matter. Hard-wrap all lines at 80 columns.`;
        const descriptionGuideline = getDescriptionInstruction();
        const oneLineCommitGuideline = getOneLineCommitInstruction();
        const scopeInstruction = getScopeInstruction();
   -    const generalGuidelines = `Use the present tense. Lines must not be longer than 74 characters. Use ${language} for the commit message.`;
   +    const generalGuidelines = `Use the present tense. Lines must not be longer than 80 characters. Use ${language} for the commit message.`;
        const userInputContext = userInputCodeContext(context);
        const content = `${missionStatement}
    ${diffInstruction}
    ${conventionGuidelines}
   +${formatGuidelines}
    ${descriptionGuideline}
    ${oneLineCommitGuideline}
    ${scopeInstruction}
   @@ -85408,6 +85410,11 @@ var generateCommitString = (type2, message) => {
    };
    var getConsistencyContent = (translation4) => {
   +  if (!config4.OCO_EMOJI) {
   +    const title = "Make the server port configurable";
   +    const description = config4.OCO_DESCRIPTION && !config4.OCO_ONE_LINE_COMMIT ? "Read the listening port from the environment while preserving the local\nfallback. This lets deployments select a port without changing source." : "";
   +    return [title, description].filter(Boolean).join("\n\n");
   +  }
      const fixMessage = config4.OCO_OMIT_SCOPE && translation4.commitFixOmitScope ? translation4.commitFixOmitScope : translation4.commitFix;
   ```
   * .opencommit
      ```
      #OCO_MODEL=anthropic/claude-sonnet-4-6
      #OCO_API_CUSTOM_HEADERS=undefined
      OCO_MODEL=@preset/opencommit-sol-xhigh
      OCO_API_CUSTOM_HEADERS='{}'
      OCO_API_URL=https://openrouter.ai/api/v1
      OCO_API_KEY=
      OCO_AI_PROVIDER=openai
      OCO_TOKENS_MAX_INPUT=400000
      OCO_TOKENS_MAX_OUTPUT=10000
      OCO_DESCRIPTION=true
      OCO_EMOJI=false
      OCO_LANGUAGE=en
      OCO_MESSAGE_TEMPLATE_PLACEHOLDER=$msg
      OCO_PROMPT_MODULE=conventional-commit
      OCO_ONE_LINE_COMMIT=false
      OCO_TEST_MOCK_TYPE=commit-message
      OCO_OMIT_SCOPE=false
      OCO_GITPUSH=false
      OCO_WHY=false
      OCO_HOOK_AUTO_UNCOMMENT=false
      ```


### Install AI skills

Both installers support local links, remote copies from GitHub, a selected
revision, a destination home, a dry run, and explicit replacement with `force`.
The Bash installer defaults to remote mode; the Windows installer defaults to
local mode. Without `force`, existing paths are preserved. With `force`, current
skill paths are replaced and discontinued managed skills are removed only when
their installed content or link is unchanged. Modified discontinued skills are
preserved and removed from the control file.

The installers also install `codex-session-stats` under the destination's
`.local/bin/`. It requires Python 3 with `sqlite3` and `zoneinfo`, but does not
need the Poetry environment. The Bash installer appends a PATH export to the
destination's `.bashrc` when `.local/bin` is not already configured there. Open
a new Bash shell and restart Codex afterward. On Windows, the installer adds it
to the current user's `PATH` when needed; restart Codex afterward. For another user's destination,
add that directory to the selected user's `PATH` separately. After installation,
run `codex-session-stats --help` in a new shell to check command discovery.
They also install [the Copilot session hook](.copilot/hooks/current-session.json),
which supplies the root session ID to Copilot CLI without editing its other hooks
or settings. Restart Copilot CLI after installation to load it. If `COPILOT_HOME`
uses another directory, expose the hook in that directory's `hooks/` folder.

With the Bash script, install from GitHub in remote mode:

```bash
bash install-ia-skills.sh --mode remote --dry-run
bash install-ia-skills.sh --mode remote
```

To link a separate local checkout on Linux, run
`bash install-ia-skills.sh --mode local --destination PATH`. The source is the
directory containing the script. The source and destination must differ; when
this repository is the home directory itself, the skills are already in place
and local installation is unnecessary. To use remote mode without a checkout,
download just the Bash script from this repository first:

```bash
curl -fsSL https://raw.githubusercontent.com/evandrocoan/dotfiles/master/install-ia-skills.sh -o /tmp/install-ia-skills.sh
bash /tmp/install-ia-skills.sh --mode remote
```

From PowerShell in this checkout, link its skills into the Windows user profile:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\install-ia-skills-windows.ps1 -DryRun
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\install-ia-skills-windows.ps1
```

[The Windows installer](install-ia-skills-windows.ps1) defaults to `-Mode Local`:
it links each skill from this checkout into `%USERPROFILE%\.claude\skills`,
adds a directory link for Codex under `%USERPROFILE%\.agents\skills`, and links
the shared global instructions for Claude, Codex, and Copilot. Keep the checkout
at its current path; edits and `git pull` updates then flow through the links.
Run the installer again after adding a new skill.
To replace existing remote copies with links to this checkout, open PowerShell
as administrator (or enable Windows Developer Mode) and run:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\install-ia-skills-windows.ps1 -Mode Local -Force
```

To install without relying on a local checkout, use `-Mode Remote`. This mode
downloads the selected GitHub ref and copies the skill directories and global
instructions into the Windows profile. It still creates directory links for Codex:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\install-ia-skills-windows.ps1 -Mode Remote -DryRun
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\install-ia-skills-windows.ps1 -Mode Remote
```

Use `-Ref branch-or-tag` to select another GitHub revision. Remote dry runs also
download the archive so they can list the skills it contains. The script can be
downloaded and run by itself; a checkout is needed only for local mode:

```powershell
$installer = Join-Path $env:TEMP 'install-ia-skills-windows.ps1'
Invoke-WebRequest 'https://raw.githubusercontent.com/evandrocoan/dotfiles/master/install-ia-skills-windows.ps1' -OutFile $installer -UseBasicParsing
powershell.exe -NoProfile -ExecutionPolicy Bypass -File $installer -Mode Remote
```

Use `-Destination 'C:\path\to\another\home'` to target a different Windows user
home. Use `-Force` on Windows or `--force` on Linux to replace installed entries
or switch modes; preview the changes with `-DryRun` or `--dry-run` first. The
installers never select Claude's `skills\synced` or Codex's `.system` skills.
Windows keeps its control file at
`%USERPROFILE%\.local\state\install-ia-skills\windows-manifest.json`; Bash uses
`~/.local/state/install-ia-skills/manifest`. Keep using the same installer for
updates to a given destination because these control files are independent. If
Windows denies symbolic-link creation for directory skills, the installer uses
junctions instead. File links in local mode still require Developer Mode or an
administrator PowerShell session.

### Update the shared skill creator

The shared [creator entrypoint](.claude/skills/skill-creator/SKILL.md) contains local adaptations
for Claude, Codex, and Copilot. [UPSTREAM.md](.claude/skills/skill-creator/UPSTREAM.md) preserves
the imported Codex authoring guide. The
[upstream manifest](.claude/skills/skill-creator/upstream-manifest.json) identifies every imported
resource, its destination, and its SHA-256. Customize the entrypoint or the skill that already
owns a policy; do not customize imported files or the runtime-owned system package.

After a Codex update, refresh the imported snapshot through a reviewed comparison:

1. Locate the system package at `skills/.system/skill-creator` inside the active Codex home
   (normally `~/.codex`). Check the complete source inventory, including additions and removals.
   Stop for unexpected symbolic links, special files, or a new source path that collides with a
   locally owned destination. The source `SKILL.md` maps to `UPSTREAM.md`; other imported paths
   retain their relative names. The local `SKILL.md` and `upstream-manifest.json` are reserved.
2. Before replacement, check that every currently imported destination still matches its manifest
   hash. Resolve local edits, missing files, or unexpected path changes first. Do not overwrite
   them as part of a refresh. Compare the incoming source with the imported snapshot and review
   changed instructions against the entrypoint's adaptations and the owning shared skills.
3. Preserve a temporary copy of the current package. Copy only the reviewed imported files to
   their mapped destinations. Remove an obsolete file only if the old manifest owns it and its
   bytes still match that manifest. Preserve local files, the license, helper paths, and resources.
   Do not copy the system package over the entire shared directory or synchronize it blindly.
4. Update the manifest's file mappings and SHA-256 values from the reviewed source bytes. Verify
   every mapped destination against those bytes and the complete imported inventory before
   accepting the new manifest. Record a source release only when it can be reliably attributed
   to this snapshot; otherwise keep `source_release` as `null`.
5. Validate the shared package, changed references, and client exposure links. The existing
   `scripts/quick_validate.py` helper inside the package checks basic skill shape; it does not
   prove policy consistency. Recheck the entrypoint's adaptations, review the scoped diff, and
   restart or reload clients to discover the new instructions. Git delivery is a separate action.

For example, ask the agent in this checkout to perform the refresh with this request:

```text
Refresh the shared skill-creator from my installed Codex system package using the README procedure
and upstream manifest. Review all upstream additions, changes, and removals, preserve the local
entrypoint and existing policy owners, validate the result, and do not commit the changes.
```

Codex uses the shared creator through `.agents/skills/skill-creator`. Its system copy remains
available as the update source. This repository's `.codex/config.toml` disables only that system
entry with a path relative to the configuration directory:

```toml
[[skills.config]]
path = "skills/.system/skill-creator/SKILL.md"
enabled = false
```

Restart Codex after changing the override. Check that the shared entry is enabled and the system
entry is disabled; do not disable by name, because both entries use `skill-creator`. A Claude-only
machine can use the imported shared package without an installed Codex source; refresh it in a
checkout that has that source, then distribute the reviewed package through the skill installer.

### Python scripts environment

Dependencies for scripts in `~/scripts/` are managed with [Poetry](https://python-poetry.org).

#### Install Poetry (if not already installed)

Do **not** use `pip install --user poetry` — it pollutes `~/.local/bin` with Poetry's own dependencies. Use the official installer instead:

```bash
sudo apt install python3-poetry
```

#### Create the virtual environment

```bash
cd ~/scripts
poetry config virtualenvs.in-project true --local
poetry install
```

This creates `~/scripts/.venv/` and installs all dependencies from `poetry.lock`.

Scripts in `~/.local/bin/` that use this environment have their shebang pointing directly to `~/scripts/.venv/bin/python`, so they work without any manual activation.
The skill installers distribute `codex-session-stats` separately; it uses an available Python 3
interpreter and the standard library for its reports. Its optional GitLab monitor uses
the existing `websockets` package only when connecting to the native Codex app server.

#### Add a new dependency

```bash
cd ~/scripts
poetry add <package>
```

#### Update dependencies

```bash
cd ~/scripts
poetry update
```

#### Mattermost notification tray

The [tray client](scripts/mattermost_tray.py) mirrors the browser's Mattermost notification
indicator: grey for no unread activity, blue for unread messages, and red for mentions or private
messages. An amber question mark means that the browser reports are unavailable or stale, or that
the local server cannot be reached. Mattermost's own notification and mute settings apply.

The existing [screen monitor API](scripts/monitor_screen_lock.py) runs on loopback using the
scripts Poetry environment. The tray uses system Python with the installed GTK/PyGObject and
Ayatana AppIndicator bindings. Install or update the startup files:

```bash
install -d ~/.config/systemd/user ~/.config/autostart
install -m 0644 ~/scripts/install/systemd/user/monitor_screen_locked.service ~/.config/systemd/user/
install -m 0644 ~/scripts/install/systemd/user/mattermost-tray.service ~/.config/systemd/user/
install -m 0644 ~/scripts/install/autostart/mattermost-tray.desktop ~/.config/autostart/
systemctl --user daemon-reload
systemctl --user enable --now monitor_screen_locked.service
systemctl --user import-environment DISPLAY XAUTHORITY DBUS_SESSION_BUS_ADDRESS
systemctl --user restart mattermost-tray.service
```

With the API running, open [the local userscript installer](http://127.0.0.1:8000/mattermost-tray.user.js)
in Chrome and confirm the update in Tampermonkey. It preserves the existing script name and namespace.
Reload the Mattermost tab afterward and keep it open. The canonical source is
[the userscript in this repository](scripts/tampermonkey/mattermost-auto-status-based-on-screen-lock.user.js).
After updating that source, repeat the Tampermonkey update; restarting the server alone does not
update the browser's installed copy.

The tray sends no Mattermost credentials or message contents to the API. A closed or sleeping tab
may retain its last report until the freshness timeout; the menu distinguishes unavailable browser
reports from an unreachable API. To diagnose or recover:

```bash
systemctl --user status monitor_screen_locked.service mattermost-tray.service
journalctl --user -u monitor_screen_locked.service -u mattermost-tray.service -n 50
curl --fail http://127.0.0.1:8000/mattermost/notifications
systemctl --user restart monitor_screen_locked.service mattermost-tray.service
```

The screen-lock presence query detects an active Light Locker or XScreenSaver automatically.
Light Locker uses the installed `gdbus` and `loginctl` tools; XScreenSaver uses
`xscreensaver-command -time`. Only the active provider's query tools are needed. Unavailable or
unrecognized observations return HTTP 503; failed screen checks do not prevent notification
reporting. After updating the Python script, restart `monitor_screen_locked.service` and check
`http://127.0.0.1:8000/screen-status`. The notification indicator requires a loaded channel
view and recognized Mattermost favicons; other pages show unavailable status.

To remove the tray, stop `mattermost-tray.service` and remove its installed unit and autostart file.
The shared screen monitor can remain running. To remove the complete integration, also disable the
Tampermonkey script and run:

```bash
systemctl --user stop mattermost-tray.service
systemctl --user disable --now monitor_screen_locked.service
rm ~/.config/systemd/user/mattermost-tray.service ~/.config/autostart/mattermost-tray.desktop
rm ~/.config/systemd/user/monitor_screen_locked.service
systemctl --user daemon-reload
```

#### Codex session statistics

[`~/.local/bin/codex-session-stats`](.local/bin/codex-session-stats) reads the
local Codex session history and ranks completed, user-initiated executions by
wall-clock duration. Its report includes the model used, the longest interval
without events, start and end times, overlapping activity, project, and user
request.

Inside a client's active task, `current` reports its effective model and reasoning
effort. Choose the client explicitly when one client launches another:

```bash
codex-session-stats current --client codex --format json
codex-session-stats current --client claude --format json
codex-session-stats current --client copilot --session-id SESSION_ID --format json
```

Codex uses the acting `CODEX_THREAD_ID`. Claude uses `CLAUDE_CODE_SESSION_ID` and
its latest pending tool call; native `perTurnEffort` must identify the effective
effort. An environment effort alone may be inherited and is not enough. Copilot
uses the ID supplied by the installed
session hook and its active turn in the event log. Native Claude/Copilot subagents
need their own `--agent-id`; missing child evidence never falls back to a parent.

The default `auto` selector checks visible Codex/Claude IDs and rejects multiple
identities. It does not discover a Copilot session or establish which client
owns inherited variables; use an explicit selector for acting-agent checks.
Missing current model/effort, incomplete records, and completed turns are errors.
Saved configuration values are not substitutes for current runtime evidence.

`--claude-statusline` accepts the documented native status-line JSON on stdin,
with a matching caller session ID,
including its explicit convention that an absent effort field means the current
model does not support it. This returns `reasoning_effort: null` and
`reasoning_effort_status: unsupported`; unavailable transcript data is an error.
Outside a client, use `codex-session-stats current --help` to inspect the options.

Run the report with:

```bash
codex-session-stats
```

Use `codex-session-stats --help` to see the available filters, output formats,
timezone selection, and options for including active executions or subagents.

To locate a prior Codex or Claude conversation, run
`codex-session-stats find "literal text"`. The search reads both clients' local histories and
shows the current chat title, client, session ID, date, matching excerpts, and source file links
with line numbers. Existing duration reports keep the same command and options.

Prefer a full merge-request URL as the query to distinguish projects. When only the number is
known, use `codex-session-stats find --mr 34 --project some-project`; the project filter matches
the working directory, title, or matching message. This finds mentions, so read the source before
assuming the conversation contains a review. `--agent claude` or `--agent codex` selects one client.

Use `codex-session-stats find --help` for date, role, session, output-format and result-limit options.
Searches stream the histories without creating an index or changing client files. JSON output
includes coverage diagnostics; text diagnostics go to standard error in every format. Missing
roots and unreadable or malformed candidate records must be considered before treating an empty
result as conclusive. Subagents and inherited compacted transcripts are opt-in; tools and reasoning
are excluded. Identical mirrored messages are grouped while repeated messages at distinct times
remain separately searchable.


#### Automatic GitLab MR review

`codex-session-stats monitor-gitlab` uses one durable FIFO and one periodic consumer for all
configured GitLab repositories. Each configured reviewer runs in order after either success or
any terminal failure. Unstarted automatic events for the same MR share one pending round at the
first event's FIFO position, using the latest admitted commit and current discussions. Original
events remain visible with an administrative coalescing outcome; that outcome does not claim a
completed review. Previously admitted human work and already-started work remain separate. There is
no credit classifier or fallback mode. Each reviewer receives the MR link and workspace, reads
context as needed, investigates and tests, and publishes findings during its review directly through
the existing ordinary GitLab MCP. It finishes with a readable summary, without a final JSON review
report. The next reviewer
reads the actual discussions and earlier summary: separate defects on the same line can have
separate threads. Another reproduction of the same defect, impact and correction stays in the
native summary. Useful new impact or safe-fix guidance remains eligible in an open thread.
Closed concerns, including those closed without explanation, stay resolved or will not fix;
reviewers do not reopen or recreate them. Closure alone does not prove the code was fixed.
All failures remain visible; an entirely failed round waits for the configured interval before
retrying. Execution recovery preserves completed stages and workspace; already published comments remain in GitLab.
An omitted GitLab diff does not block dispatch. The model investigates local Git at the MR's exact
base/start/head objects in that workspace.

Each reviewer first completes a full code review to establish its own baseline. Later automatic
code reviews can focus on changes since that review, including the surrounding context needed to
assess them. The reviewer verifies ancestry and the current target and diff basis; missing or
uncertain coverage, changed basis, rewritten history, or an explicit restart calls for a full
review. Both reviewers still read complete discussions and review applicable child MRs.

New review stages receive a dedicated temporary directory under `/tmp/codex-monitor`.
After confirming that the original review ended, the consumer checks its registered directory,
Docker bind mounts and local mounts. Closed or unloaded Codex chats stay eligible once the
original turn is authenticated. Human questions and manually resumed Claude executions with
unproven resources retain the directory. On a removal permission error, the consumer repeats
the directory and mount checks and uses existing noninteractive `sudo` for that deletion.
`status` reports the path, cleanup state and pending reason. Blocked cleanup is retried on later
ticks independently of the review result. Unregistered folders require separate operator
inspection.

`status` includes each job's `last_error`, current stages and previous `rounds`. Claude stages
include their native `name`, `session`, saved result or error, and a copyable `resume_command`
to open the conversation later in the CLI using its original directory and native history.
Saved conversations do not keep an idle process or require a browser connection.

The monitor handles the FIFO and native execution; Claude and Codex read and publish through the
normal GitLab tools. Both read complete discussions, including the other's findings, and explain
verified fixes or invalid concerns before resolving. New stages have no private review MCP or
monitor send journal. The model checks the current open MR, refs, bounded human request and full
thread before writing, and reads GitLab before retrying an uncertain send. These instructions do
not provide the retired helper's deterministic per-call publication checks or exactly-once recovery.
The installed MCP returns no note revisions for resolution success; a resolution-only change may
therefore cause one extra ordinary review. Unknown native execution still keeps the single slot. Actual final questions retain native holds;
a sufficient human answer is required before further mutable work on that MR.

Requirements: Linux, Python 3.11+, the existing Poetry environment, and the existing GitLab MCP
credential in Codex configuration for the selected HTTPS origin. Install the optional tool group:

```bash
cd ~/scripts
poetry install --with monitor-tools
```

The native app connection uses `websockets`; new reviews connect to the existing shared GitLab HTTP
MCP, whose startup catalog includes the MR tools and individual CI readers configured in
[`compose.yaml`](scripts/gitlab-mcp/compose.yaml) (see [Shared GitLab MCP](#shared-gitlab-mcp)). The reviewer permission
profile and tool approvals are supplied per launch; no global permission installation is needed.
Unrelated commands, help and offline status do not import these optional packages. Claude uses the
installed, signed-in CLI and its subscription in finite print mode under the existing user systemd
manager; no new inference API key is configured. Run `claude auth login` when its existing login
needs renewal.

For a new installation, create private JSON connection settings and an adjacent analysis TOML:

```bash
codex-session-stats monitor-gitlab configure \
  --project-url https://gitlab.example.com/group/project --project-id 123 --mcp-server gitlab
```

The existing installation can keep its `analysis_config` reference. In that TOML, rename `model`
to `codex_model` and `model_reasoning_effort` to `codex_effort`, preserving their values. Model,
reviewer order, projects and schedule belong in that TOML. For example:

```toml
codex_model = "gpt-6.1-sol"
codex_effort = "xhigh"
codex_project_name = "example-review-project"
reviewers = ["claude", "codex"]
parallel = 1
history_limit = 2000

gitlab_url = "https://gitlab.example.com"
projects = [{ id = 123, path = "group/project" }, { id = 456, path = "group/other" }]

timezone = "America/Sao_Paulo"
weekdays = [0, 1, 2, 3, 4, 5]
open_hour = 7
close_hour = 22
interval_minutes = 15
```

Use `reviewers = ["codex", "claude"]` for the reverse order, or a single item to enable just one.
Optional `claude_model` defaults to `claude-opus-5-5`; an explicit value overrides this default.
Optional `claude_effort` (`low`, `medium`, `high`, `xhigh`, `max`) passes an explicit CLI setting;
when omitted, Claude inherits its own effort settings. Optional `review_timeout_seconds` defaults to 1800. A timed-out known
execution is interrupted and observed before the next reviewer starts. Existing single-project
`project_id`/`project_path` settings are also accepted instead of `projects`. Both forms share the
same FIFO, keyed by repository ID plus MR IID. New jobs snapshot their reviewer order.

`history_limit` defaults to 2,000 rows **per group**, independently for jobs, MR
records, metadata, and compact retired-job identity markers. Lowering it takes effect on the next
successful tick. Active work, retries, holds, unread notices, operator-restart
receipts, and identities still needed by recognized chats stay in place, so a protected group can
exceed the limit. Closed/merged MRs require a validated state read before retirement; a project
removed from configuration can be retired only after its remaining work and receipt dependencies
are gone. When an old chat expires from monitor intake, it remains usable manually with the ordinary
GitLab MCP. This counts database rows, not bytes: large values can still occupy space inside a row,
and SQLite may keep freed pages in the database file for reuse instead of shrinking it.

A named Codex project supplies its ordered folders and primary directory to both reviewers.
For a new installation, replace the generated `workspace` setting in the analysis TOML with
`codex_project_name = "NAME"` (the two settings cannot coexist). Then bind it with
`codex-session-stats monitor-gitlab select-project --name NAME`; an existing binding is retained.
Each new round reads the current project folders and saves one list for both reviewers, including
across restarts. Add or remove folders in Codex; the next round follows that change automatically.
Without a named project, `workspace` selects the local directory relative to the TOML.

During admitted reviews, both models can run commands, edit files, switch branches and run tests
without command approvals in these folders and their necessary shared Git metadata. Claude uses
the same primary directory plus `--add-dir` for the others. The model chooses the repository,
branch and test command and must preserve pre-existing work and verify the actual MR revision.
The monitor does not map repositories to folders or prepare checkouts. The ordinary GitLab diff/file
tools remain available. Codex reviews use native full access and direct networking; Claude review
shells run without a sandbox. Both have the account's host access, including Docker and files
outside these folders. Claude's native file-tool rules remain scoped, but do not constrain Bash.
Queue/native validators remain application checks, not an OS boundary against these trusted
processes. Intake explicitly selects read-only permissions. Manual Codex turns may inherit the
last review's permissions; no automatic reset occurs. These launch settings do not serialize
manual turns you start directly in the Codex app or Claude CLI.

The monitor unit selects the existing GCR SSH agent at `%t/gcr/ssh`; Codex command launches receive
the same socket even when the app-server inherited another agent. To diagnose SSH, run
`SSH_AUTH_SOCK="$XDG_RUNTIME_DIR/gcr/ssh" ssh-add -l` and verify the intended public fingerprints.
Install the updated monitor unit and reload systemd using the commands below.

Open **Codex Monitor** from the applications menu for the GUI, or run `codex-monitor` for
Codex CLI in the current terminal. Both use the same native managed server. `codex-monitor --gui`
opens the GUI; if the verified GUI is already running, the launcher brings its window to the front.
When its last window was closed, the launcher asks that GUI to show a window again.
CLI arguments and working directory are preserved. Closing either client leaves the server and
other work running. App tools become available when the GUI connects and reconnect after reopening.

On startup or verified reconnection, the launcher raises the shared server's soft open-file limit
to at least 50,000 without lowering a higher limit or changing its hard limit. A hard limit below
50,000 is reported rather than changed. This applies to servers admitted through Codex Monitor;
a server started independently needs to be admitted by the launcher before this adjustment occurs.
Check the running server's PID with `codex-monitor --status`, then inspect its actual limit:

```bash
prlimit --pid PID --nofile
```

The higher limit gives the server more room for files, pipes and sockets; it does not repair a
leak. Existing processes receive the adjustment on the next verified launcher admission, while
new servers receive it during startup. Neither operation requires restarting active work.

The [launcher](.local/bin/codex-monitor) uses the existing Poetry `monitor-tools` environment and
[shared lifecycle owner](scripts/codex_monitor_launcher.py). Before starting a cold server, it
prepares only the static options required by the Desktop app tools. A changed config gets an exact
private `config.toml.before-monitor-*.bak`; an already prepared file is untouched. The launcher
preserves permission profiles, network settings and approval policy. It never restarts a live
incompatible server: finish work and close its clients normally before changing the server mode.

Startup and failure messages go to the terminal. The desktop shortcut also uses notifications for
confirmed results and a persistent error dialog for failures. A connected interface is announced
only after genuine GUI traffic and the app-tool catalog have succeeded. Server startup alone is
reported as startup, without claiming that an earlier unrelated failure recovered.

The [desktop entry](.local/share/applications/codex-monitor.desktop) passes `--gui --disable-gpu`,
so the GUI draws without the video card and uses more CPU instead. A crashed GPU process once left
the app's crash handler holding the dead process, which froze every Codex window. The launcher
passes these options only when it starts the GUI; with a Codex window already open, it just brings
that window to the front. To use the video card again, remove `--disable-gpu` from the entry's
`Exec` line, close Codex and reopen it. Direct launch with explicit installed paths remains
available:

```bash
codex-session-stats monitor-gitlab launch-app \
  --app path/to/ChatGPT --codex path/to/resources/codex
codex-session-stats monitor-gitlab launch-cli \
  --codex path/to/resources/codex --cli path/to/installed/codex -- --no-alt-screen
```

Before stopping anything for recovery, run `codex-monitor --status` for passive JSON diagnostics,
then `codex-monitor --check` to also verify the native protocol and effective bootstrap configuration.
Both commands leave configuration, queue, health and registration state unchanged. `--check` exits
nonzero when verification fails or another same-home app-server would block a cold recovery,
including a separate VS Code Codex extension. Finish those clients normally first. The current
Monitor GUI/CLI also need normal closure before an explicit cold recovery; diagnostics report that
separately. These observations reserve no startup capacity, so the launcher still rechecks ownership.
GUI tools reported as `last_validated` refer to matching live processes and the last verified binding,
not a newly executed app-tool call. `-- --status` forwards that argument to the ordinary Codex CLI.

A fresh connection from the registered GUI can recognize a compatible replacement server after
the previous registered native process has terminated. It verifies the new peer, executable,
bootstrap environment, effective configuration and protocol before updating registration. The
GUI must still complete its normal handshake and tool validation. Incompatible servers, live
previous owners and uncertain evidence are preserved and reported. Requests already sent on an
older connection are never replayed; reconcile interrupted work before retrying it.

For lower-level diagnostics, inspect the private per-home directory under
`$XDG_RUNTIME_DIR/codex-session-stats/shared-*` and the existing queue status. `ready.json` identifies
the independent native process; `gui-ready.json` identifies a connected GUI and its tools. Neither
file alone proves that a process is live. Do not remove native sockets or kill processes to clear
an opening error.

To shut the shared server down after work finishes, run `codex-monitor --stop`. It waits briefly
for a startup in progress, authenticates the server like `--status`, stops it through the native
manager and confirms that the process and its socket are gone. It refuses while a Codex Monitor
GUI is open or starting, or while the GitLab review consumer is working or a review is running;
`codex-monitor --stop --force` stops it anyway and lists what was interrupted. An interrupted
review's outcome is uncertain; check the queue status before retrying it. CLI sessions opened with
`codex-monitor` are disconnected without being detected first. A server that fails authentication
is never stopped by `--stop`, even with `--force`; the error prints the manual
`codex app-server daemon stop` command for its `CODEX_HOME`. While the server is stopped, monitor
work that needs Codex reports the connection as unavailable. Close any interrupted Codex Monitor
window, then open `codex-monitor` again to start a new server.

**Preparation candidate; not released for production application.**

The optional [permission migration operator](scripts/codex_permission_migration.py) prepares the
inspected legacy workspace/network policy as the named `local-workspace` default, retaining
existing approvals and profiles. It preserves the old workspace network table because the current
interactive CLI explicitly requests the legacy mode. The server default uses the named profile;
the CLI retains its existing access through that compatibility setting. Revalidate both paths
after a Codex update. Use the existing Poetry `monitor-tools` environment. From
`scripts/`, inspect `poetry run python codex_permission_migration.py --help` before preparing:

```bash
poetry run python codex_permission_migration.py prepare \
  --monitor-config "$HOME/.config/codex-session-stats/gitlab-monitor.json" \
  --native path/to/current/native --native path/to/other/installed/native \
  --context path/to/workspace --artifact path/to/new/private/artifact
```

The first native must match the current authenticated GUI server. Include every installed CLI/native
selection and each intended workspace context. Preparation requires the current verified Codex Monitor
connection and leaves the real config unchanged. Keep the private artifact directory and printed
manifest SHA-256; prepare and apply from the same terminal environment. Changed config, source layers,
monitor JSON or its referenced analysis TOML, code, packages, candidate bytes/metadata or relevant
environment require a new preparation. The selected queue is bound to those monitor sources;
changing them also prevents an unchanged-file result from bypassing the checks.

Application is a separate, explicitly released operator step. Pause the previously active
`codex-gitlab-monitor.timer` and `codex-monitor-alert.timer`, let their services and issued reviews
finish normally, and close GUI/CLI clients normally. The operator requires all four timer/service
units inactive, no running queue obligation and verified cold native ownership. It starts only its
owned configuration reader, stops it normally and reacquires native exclusion before publication.
After reviewing the preview and releasing this handoff, run:

```bash
poetry run python codex_permission_migration.py apply \
  --artifact path/to/private/artifact --manifest-sha256 SHA256 --after-normal-close
```

Success names an exact private backup and records `application.json`. Repeating apply reports an
unchanged file; neither result confirms client activation. Reopen the app and CLI, verify new-chat
defaults, retained old-chat scopes and explicit monitor roles, then resume only the timers paused for
this handoff. The operator never changes schedules. Its private `reader-*` directories contain the
native diagnostics and observed shutdown state. A failure after reader startup reports that activity;
a failure after replacement reports the write and backup without another overwrite.

For recovery after a successful application, close clients and establish the same scheduling/work
conditions, then use `recover` with the same artifact, manifest SHA-256 and `--after-normal-close`.
It restores the exact backup while the target still has the recorded applied contents. Historical
timestamps, same-byte replacement and updates to the recovery code do not invalidate those contents;
no new artifact or publication receipt is required. Changed target/backup contents prevent recovery.
The existing native/layer/consumer checks remain, and fresh observations detect edits during recovery.
A failed post-write confirmation requires inspection of the reported backup and target; the operator
does not automatically roll back.

The active generation uses a private queue under
`~/.local/state/codex-session-stats-queue/`, selected by `active-generation.json`. Compatible CLI, skill, reviewer,
model and effort changes keep the same queue, including retries and open questions. New rounds
pick up changed instructions automatically. Both reviewers and selective retries share the
round's instructions. A changed revision starts a fresh Codex chat without changing past chats.
Existing admissions keep their reviewers and prepared stages keep their model settings.

For an update, stop scheduling before replacing the runtime:

```bash
systemctl --user stop codex-gitlab-monitor.timer codex-gitlab-monitor.service
codex-session-stats monitor-gitlab status
```

Use the previous installation to identify each unfinished automatic execution and let it finish.
For Claude, verify that the registered unit, invocation, cgroup and exit recorder have ended.
An inactive consumer alone is insufficient. Keep unrelated chats and the shared server running.
Install the validated files only after confirming termination. Check the updated installation:

```bash
codex-session-stats monitor-gitlab preflight --check-only
codex-session-stats monitor-gitlab status
```

Check `queue_ready` and `clients_ready` separately. Preflight checks the selected store and the
project and account prerequisites of configured and outstanding reviewers. It does not dispatch
a review. Confirm the original queue and outstanding work are intact. If the selected database is
missing, empty or incompatible, stop and investigate the selection and storage before proceeding.
When the checks pass, resume a previously active schedule:

```bash
systemctl --user start codex-gitlab-monitor.timer
```

Use `codex-session-stats monitor-gitlab initialize` for first setup. Reserve
`codex-session-stats monitor-gitlab activate` for a deliberate queue replacement under the same
exclusion and validation procedure. Replacement preserves completed coverage, latest observations
and eligible pending changes, which run as fresh work. It abandons old questions, native retries
and operator restarts. Previous chats and files remain evidence. Public comments remain in GitLab
and unfinished work may repeat them. Reverting compatible settings keeps the selected queue.
Never select an archived database to roll back. Manual work in other chats is independent.

Install the oneshot service and its 15-minute timer. When updating a continuous installation,
first stop the timer and disable the old service's login startup without stopping its process:

```bash
systemctl --user stop codex-gitlab-monitor.timer
systemctl --user disable codex-gitlab-monitor.service
```

Then install and load the unit before stopping the old process. Its scoped `KillMode=process`
preserves already issued reviewers when the monitor exits. New Claude executions use transient
user services created automatically; no extra unit file or timer needs installation:

```bash
cp ~/scripts/install/systemd/user/codex-gitlab-monitor.service ~/.config/systemd/user/
cp ~/scripts/install/systemd/user/codex-gitlab-monitor.timer ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user stop codex-gitlab-monitor.service
systemctl --user enable --now codex-gitlab-monitor.timer
```

Each trigger runs one bounded cycle and exits. It first handles registered work, completion,
timeout and ready publication, then observes pending questions and starts eligible work. Claude and
Codex continue independently between triggers; the next cycle reconnects to the saved execution.
Completion, timeout and human-answer pickup normally wait until the next 15-minute trigger.
The TOML interval/window governs automatic inventory; existing work and recovery can proceed after
22:00. A failed cycle leaves its saved state for the next trigger. An inactive service between
triggers is normal; keep the timer enabled. No resident monitor or scan helper is required.

The monitor compares each direct GitLab read of the current commit and discussions with the
previous observation. A changed commit or discussion, including a new comment from either
reviewer, queues work for the configured reviewers regardless of tool results. Pending changes
for the same MR can share a review round.

After all configured reviewers run, only reviewers that failed return to the end of the same
queue, waiting at least the configured interval before another attempt. Successful reviewers do
not repeat. This also covers earlier partial successes in the current queue; current automatic questions keep their existing holds. Model and effort are already selected by
the monitor configuration, without an additional model-choice question in each review. New stages
show the complete review request in the native chat, including the MR link, reason and workspace.
The queue retains that same message for recovery; reviewers do not need to open an input JSON file.
HTTP operations respect the cycle's total deadline even with slowly arriving data. The unit also
has a 14-minute final timeout; its process-only stop policy preserves native reviewers for recovery.

Run `codex-session-stats monitor-gitlab tick` for an immediate cycle. Concurrent invocations return
`cycle: busy` without disturbing the active cycle. Budget exhaustion preserves ready work for the
next cycle instead of recording a failed reviewer. Preflight checks Claude login and the user
systemd manager. The standard Claude home uses its normal native preferences; an explicitly
configured custom home keeps its separate preferences. Each Claude service has a runtime limit
and stops its descendants on failure or timeout. The next cycle confirms termination before
starting Codex; missing or ambiguous execution evidence retains the occupied slot. The private `executions` directory beside the queue retains stdout, stderr and completion
evidence; status includes the exact service unit for `systemctl --user status UNIT` diagnostics.

Use newly created MR chats normally for human requests, including after completion. The agent
handles the request directly there: no classification JSON, second model call or human-work FIFO
admission. Manual work is outside the automatic FIFO. Questions, preferences, explanations,
mixed/automatic input, `?` or trailing `w` grant no new mutable authorization.
For an automatic review paused on a real question, answer in its original chat. The agent decides
whether the answer is sufficient and continues there. The next trigger observes its actual final
and advances the remaining automatic reviewers. An unrelated reply or interrupted turn leaves the
question open. Failed resumed reviews receive the normal selective retry. Manual maintenance does
not become a code-review checkpoint; its real GitLab activity may still trigger an automatic pass.

Current reviews end with `Estado da revisão: concluída`, `Estado da revisão: não concluída`, or
`Estado da revisão: aguardando resposta`; code completion also states `Commit revisado:` and the
actual full SHA. A question saves current discussion scope before becoming a hold; a failed scope
read blocks that MR until recovery. Only the current frozen message and authenticated native final
are accepted. Tasks show their actual contributing events and available discussion changes;
missing deltas are explicit and complete current threads remain required.

Read-only diagnostics:

```bash
codex-session-stats monitor-gitlab status
codex-session-stats monitor-gitlab instructions
codex-session-stats monitor-gitlab snapshot --project 123 --mr 82
journalctl --user -u codex-gitlab-monitor.service -n 100 --no-pager
```

To deliberately abandon a terminal round waiting for a human decision and review it again from
scratch, use its job and held stage IDs from status:

```bash
codex-session-stats monitor-gitlab restart-review JOB_UUID --stage STAGE_UUID --reason "Review this round afresh"
```

This archives the old round/question and moves the same admitted work to the queue tail. Every
configured reviewer runs again with new chats; history, confirmed publications and checkpoints
remain intact. The command checks native termination, pending answers, the current open MR/head
and original source identity; it refuses unknown execution. It does not
dispatch a review. Repeating the same
command returns the original result. Late answers to the retired question remain read-only;
old chats produce no new monitor jobs. Other holds are unaffected.

To abandon an MR's pending automatic work and request a full review in fresh chats, use an original
pending job ID from status:

```bash
codex-session-stats monitor-gitlab restart-mr JOB_UUID --reason "Abandon prior work and review afresh"
```

This retires the captured pending automatic work for that MR and moves one full review of its
current commit to the FIFO tail. Existing GitLab comments remain; the native reviewer reads them
before publishing. Repeating with the same original job and
reason returns the prior result without absorbing later arrivals. Independent human requests,
pending human answers, active or unknown native execution, and closed or merged MRs block the
operation. Status exposes the representative, retired jobs, current head, reason. The reset itself sends no review comments and gives no completed-review credit.

Uncertain direct sends are checked by the native reviewer through GitLab reads. To stop
supervision, stop both service and timer. Do not erase evidence to manufacture termination or
review credit. The [architecture record](architecture/gitlab-monitor-simple-queue.md) defines the
current-generation boundaries and deliberate abandonment on update.

#### Desktop alerts for monitor failures

The bounded consumer exports private current health beside its queue. The independent
[desktop checker](scripts/codex_monitor_alert.py) checks that health and the monitor's user units
every two minutes, using the existing system Python, systemd and `notify-send`. It does not need
the Codex app to deliver an alert and never changes jobs, retries, native execution or GitLab data.

It warns about failed shared-app access, terminal reviewer failures, unresolved overdue execution,
repeated read failures, a stopped timer, a failed service, or
missing recent cycles. Repeated network/read failures require observations in distinct cycles;
explicit authentication/permission failures can alert immediately. A caught internal error is
observable even when the cycle's process exits successfully. Old stored diagnostics alone do not
produce warnings. Idle time, normal retry backoff, a valid human hold and a review within its
deadline are normal conditions.

The checker also warns when registered review directories have been pending cleanup for at
least an hour. The warning includes completed reviews and points to the cleanup reasons in
the queue status. Active reviews and directories held for a human answer are excluded.

Repeated failed executions of the same review generate a suspected-loop alert with the MR,
reviewer, commit, attempt count, elapsed time and recent errors. The detector counts distinct
native executions with unchanged input and resets when accepted results or new context appear.
The alert observes the retry history and follows the hourly reminder policy below.

Install/update the checker units from a terminal in the graphical user session:

```bash
#!/usr/bin/env bash
set -euo pipefail
install -m 0644 ~/scripts/install/systemd/user/codex-monitor-alert.service ~/.config/systemd/user/
install -m 0644 ~/scripts/install/systemd/user/codex-monitor-alert.timer ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now codex-monitor-alert.timer
```

An active failure generates a warning and repeats hourly while checks still confirm it. A matching
new successful observation can produce one recovery notice. An unrelated successful read or cycle
cannot clear a failure. Scope retirement is not a successful review. Failed desktop sends remain
pending for a later check. Popup lifetime/history depends on the desktop notification server; accepted delivery
does not prove the user read it. The checker cannot guarantee immediate warnings while the host,
user manager or desktop notification service is unavailable.

The default snapshot is `~/.local/state/codex-session-stats-queue/health.json`; private notification
state is under `~/.local/state/codex-monitor-alert/`. For a custom queue or state root, set the
checker's `--snapshot` and `--state` arguments in a user-unit override; the checker does not parse
the monitor configuration or scan native history. Missing health has a startup/resume grace;
stale health warns after two expected timer intervals plus five minutes. If you change the monitor
timer's schedule, adjust `--cycle-seconds` too; the TOML inventory interval is a separate setting.
An inactive monitor oneshot between triggers is expected.

For deliberate monitor maintenance, stop both `codex-monitor-alert.timer` and
`codex-monitor-alert.service` before pausing `codex-gitlab-monitor.timer`. After maintenance,
resume the monitor timer, then the alert timer. Pausing only the monitor is an
actionable scheduling outage while alerts are armed. Diagnose with
`journalctl --user -u codex-monitor-alert.service -n 50 --no-pager` and the existing monitor
status/journal commands. Do not delete queue state to clear an alert.

To remove only desktop alerts, disable and stop `codex-monitor-alert.timer`, stop
`codex-monitor-alert.service`, remove its installed service/timer files from
`~/.config/systemd/user/`, and reload the user manager. This does not
stop the review monitor. Notification state may be removed separately after its checker stops.

### Build and install Codex from the fork

Use the [Codex fork](https://github.com/evandroforks/codex-server) and its `dev.Dockerfile` to
build a complete CLI package. Run the commands below from the root of the **Codex clone**,
at the reviewed commit you intend to install. If needed, obtain the clone with
`git clone https://github.com/evandroforks/codex-server.git`, then enter its directory.
When the desired commit exists only locally, publish it from that clone with
`git push origin main` before using a fresh clone on another machine.

For Linux x86_64, build the image and package with reusable Cargo caches. The explicit GNU
target matches the Docker toolchain. The package version and directory identify the selected
commit, and the Dockerfile verifies the Codex-built V8 artifacts used by the build.

```bash
#!/usr/bin/env bash
set -euo pipefail

FORK_REVISION="$(git rev-parse --short=12 HEAD)"
mkdir -p codex-rs/target/dev-cargo codex-rs/target/dev-build

docker build -f dev.Dockerfile -t codex-server-dev:local .

docker run --rm --init \
  --mount "type=bind,src=${PWD},dst=/workspace,readonly" \
  --mount "type=bind,src=${PWD}/codex-rs/target/dev-cargo,dst=/opt/cargo" \
  --mount "type=bind,src=${PWD}/codex-rs/target/dev-build,dst=/opt/target" \
  --entrypoint just \
  codex-server-dev:local assemble-codex-package \
  --target x86_64-unknown-linux-gnu \
  --cargo-profile release \
  --package-version "0.0.0-fork.r${FORK_REVISION}" \
  --package-dir "/opt/target/package-${FORK_REVISION}"
```

The package appears under `codex-rs/target/dev-build/package-<revision>` in the Codex clone.
The assembler refuses to overwrite a populated output directory. Inspect an existing output
or choose a different package directory when rebuilding the same commit.

Activate the package from a separate terminal in the same Codex clone and at the same commit.
Finish active chats and reviews, close the GUI and CLI clients, and resolve any same-home
VS Code client reported by the launcher checks. For automatic reviews, follow the
[monitor maintenance procedure](#desktop-alerts-for-monitor-failures) to pause intake and
restore its timers after maintenance. Use the same Codex home as the launcher.

```bash
codex-monitor --status
codex-monitor --check
```

Resolve reported blockers before proceeding. The script first confirms that the current commit
has a built package, so a missing build cannot leave the shared server stopped. It then stops
the shared server through the launcher and invokes the new package's CLI to install and pin
that complete package. Read and accept the installer's replacement confirmation before
reopening the GUI.

```bash
#!/usr/bin/env bash
set -euo pipefail

FORK_REVISION="$(git rev-parse --short=12 HEAD)"
FORK_PACKAGE="${PWD}/codex-rs/target/dev-build/package-${FORK_REVISION}"

if [[ ! -x "${FORK_PACKAGE}/bin/codex" ]]; then
    printf 'Error: No package for commit %s at "%s". Build it first.\n' \
        "${FORK_REVISION}" "${FORK_PACKAGE}" >&2
    exit 1
fi

codex-monitor --stop
"${FORK_PACKAGE}/bin/codex" app-server daemon update --from-cli
codex-monitor --gui
```

Inspect `codex-monitor --status` and `codex-monitor --check` afterward. Confirm that the
selected native executable belongs to the installed fork package. Source builds may report
the workspace development version, so also check the commit-stamped package identity.
Exercise typing and conversation switching, then verify that completed subagents which are
not explicitly followed release their MCP runtimes after the idle-unload period.

The native installer pins the local package. To return to official production updates, run
`codex app-server daemon update` during a maintenance window, then reopen through the launcher
and repeat the checks above.

### Shared GitLab MCP

The user-owned fork in [`scripts/gitlab-mcp/`](./scripts/gitlab-mcp/) runs one local HTTP
server for Claude and Codex. Its Compose environment exposes `GITLAB_TOOLSETS: core,merge_requests`
plus individual CI readers through `GITLAB_TOOLS` at startup. Installed clients do not refresh the
catalog during a native turn, so required tools must be present on connection. The monitor's
per-launch grants permit reads and its review writes; unrelated pipeline mutations are excluded.
Other clients also see the added readers. Reapplying Compose recreates the service when its
configuration changes; existing MCP sessions must reconnect. Use its root `compose.yaml`, not the
upstream example under `docker/`.
The server accepts connections only through host loopback and uses each client's existing GitLab
credential. New chats must use this service instead of starting another `docker run` container.
Existing stdio clients keep their containers until their sessions close normally.

Create the private environment file without overwriting an existing one:

```bash
#!/usr/bin/env bash
set -euo pipefail
cd ~/scripts/gitlab-mcp
if [[ ! -e .env ]]; then
    install -m 0600 .env.example .env
fi
```

Set `GITLAB_MCP_IMAGE` to the tested immutable image reference (`repository@sha256:...`) and
`GITLAB_API_URL` to the intended HTTPS API endpoint. The image must already exist locally;
`pull_policy: never` prevents an implicit image change. Read the actual repository digest with
`docker image inspect <tested-image-tag> --format '{{json .RepoDigests}}'`. If that list is empty,
stop and obtain a tested, locally available repository digest; do not substitute the image ID. `.env` contains no GitLab token. The
Compose file does not forward the upstream example's token variables. Dynamic API destinations
and unauthenticated discovery remain disabled. Start and inspect the service:

```bash
#!/usr/bin/env bash
set -euo pipefail
cd ~/scripts/gitlab-mcp
docker compose -p gitlab-mcp-shared config --quiet
docker compose -p gitlab-mcp-shared up -d --wait --wait-timeout 60
docker compose -p gitlab-mcp-shared ps
curl --fail --max-time 3 http://127.0.0.1:3002/health
```

In `~/.codex/config.toml`, the canonical `mcp_servers.gitlab` uses
`url = "http://127.0.0.1:3002/mcp"` and static `http_headers` named `Private-Token` and
`X-Gitlab-Api-Url`. The latter equals the fixed server API destination. Preserve tool approval
tables, remove the old `command`, `args` and token-bearing `env`, and set the duplicate
`mcp_servers.gitlab-mcp.enabled = false`. The GitLab monitor keeps selecting `gitlab` and reads
these same headers; it rejects ambiguous credentials and a different API origin. No monitor
queue or scheduling migration is needed.

In `~/.claude.json`, `mcpServers.gitlab` uses `type: "http"`, the same loopback URL, and
`headers` with those two names. Move the existing credential from `env` into `headers`; keep
both client files mode 600. Credentials and MCP session IDs are sensitive: do not paste configs
or unredacted HTTP traces into diagnostics. The service has no server-wide GitLab token, but
retains authenticated session credentials in memory until session cleanup.

New CLI processes load the updated entries. In Codex desktop's MCP settings, verify that `gitlab`
is enabled and `gitlab-mcp` is disabled, then perform a read-only identity call in an existing chat
and a fresh user-created test chat. Return to the existing chat and repeat the call. The installed
settings screen may have no Restart button; successful calls in the actual open app are the
acceptance check. An isolated test of its bundled app-server does not replace that check.

Archiving a completed test chat releases its MCP session in the installed Codex clients.
Switching away from a chat or unsubscribing from its notifications does not prove that the chat
or its MCP connection was closed. Open connections remain subject to the server's session and
memory ceilings. Only archive user chats when their lifecycle permits it.

For an update, build and validate the fork first, record the resulting immutable image reference,
change only that pin in `.env`, and repeat the start/health checks. Use
`docker compose -p gitlab-mcp-shared logs --tail 100` and `docker stats --no-stream` to investigate
failures, keeping logs private. An unavailable server should produce a visible tool error;
validate recovery after restoration. Long-lived open responses protect active sessions from idle
expiry, while disconnected sessions are reclaimed after the configured idle interval.

Rollback snapshots are private under `~/.local/state/gitlab-mcp-migration/`. Restore only the
original GitLab entries after checking for newer edits; never copy an old whole config over newer
settings. The monitor supports the original explicit stdio token/API pair as well as HTTP.
Reload the affected clients and verify a read-only identity call before removing the shared
service with `docker compose -p gitlab-mcp-shared down` from the fork directory. This command
must not target unrelated legacy containers. Backups contain credentials: retain them privately
only as long as rollback is required.


### Mattermost MCP

The fork in [`scripts/mcp-server-mattermost/`](scripts/mcp-server-mattermost/) runs as one shared
Docker HTTP service at `http://127.0.0.1:3003/mcp`, like the GitLab service above. Codex connects to
that service instead of starting a container for each connection. The full tool catalog remains
available, including writes. Authentication uses your own Mattermost browser session, including
GitLab sign-in; no personal access token, Enterprise license or administrator account is required.

Requirements: Docker with Compose on the same machine, Codex CLI, Python 3.11 or newer, and access
from Docker to your Mattermost server. Initialize the submodule and build its image:

```bash
#!/usr/bin/env bash
set -euo pipefail
cd ~
git submodule update --init -- scripts/mcp-server-mattermost
MATTERMOST_MCP_REVISION="$(git -C scripts/mcp-server-mattermost rev-parse HEAD)"
docker build \
    --label "org.opencontainers.image.revision=${MATTERMOST_MCP_REVISION}" \
    --label org.opencontainers.image.source=https://github.com/evandroforks/mcp-server-mattermost \
    -t "local/mcp-server-mattermost:${MATTERMOST_MCP_REVISION:0:12}" \
    scripts/mcp-server-mattermost
docker image inspect --format '{{.Id}}' "local/mcp-server-mattermost:${MATTERMOST_MCP_REVISION:0:12}"
install -d -m 0700 ~/.config/mattermost-mcp
install -m 0600 scripts/mcp-server-mattermost/service.env.example ~/.config/mattermost-mcp/service.env
```

For this first installation, edit `~/.config/mattermost-mcp/service.env`: put the printed immutable
local `sha256:…` image ID in `MATTERMOST_MCP_IMAGE` and your exact Mattermost base URL in
`MATTERMOST_URL`. Retain any base path. The example defines the local port and log level. Keep
unquoted `KEY=value` lines; this file contains service settings, never a session token. Reuse an
existing file during updates rather than overwriting it with the example. The image is built
locally; its ID is not a published registry digest.

Start the persistent service from the MCP checkout:

```bash
#!/usr/bin/env bash
set -euo pipefail
cd ~/scripts/mcp-server-mattermost
docker compose --env-file "$HOME/.config/mattermost-mcp/service.env" config --quiet
docker compose --env-file "$HOME/.config/mattermost-mcp/service.env" up -d --wait
```

The committed [Compose file](scripts/mcp-server-mattermost/compose.yaml) publishes only on loopback,
uses per-client authentication, and contains no global Mattermost token. It preserves the container's
read-only filesystem, resource limits and restricted privileges. Docker restarts the service unless
explicitly stopped. Its `/tmp` scratch files are shared between connections and disappear when the
container is recreated; file tools operate inside the container, with no host directories mounted.
Use this local service only with trusted clients on your own machine/user account.

For a new Codex installation, prepare the HTTP entry. If `mattermost` already exists, retain it and
run the helper below to migrate it; do not remove and recreate it, which would lose custom settings.

```text
codex mcp add mattermost --url http://127.0.0.1:3003/mcp
```

Before the first connection, set `enabled = false` in the `[mcp_servers.mattermost]` section of
`~/.codex/config.toml`. Optional existing `startup_timeout_sec = 30` and `tool_timeout_sec = 60` can
remain. Keep the configuration private with `chmod 600 ~/.codex/config.toml`.

Sign in normally in your browser, completing GitLab authentication if applicable. In Chrome/Edge,
open Developer Tools → Application → Cookies; in Firefox use Storage → Cookies. Select your
**Mattermost** origin and copy only the value of `MMAUTHTOKEN`. Run the versioned
[session helper](scripts/mcp-server-mattermost/scripts/set-session.py) from your terminal:

```text
python3 ~/scripts/mcp-server-mattermost/scripts/set-session.py
```

Paste the cookie at its hidden prompt. Surrounding whitespace is trimmed. The helper checks that
exactly one local Compose service runs with the configured image, upstream and listener before
sending credentials. It validates `/api/v4/users/me`, stores the session in
`~/.config/mattermost-mcp/mattermost.env` and writes a private `Authorization: Bearer …` HTTP header
to the Codex Mattermost entry. Both files use mode 600. It enables Mattermost, replaces its stdio
transport settings, and exposes all tools while preserving other MCP entries, timeouts, custom
headers and approval settings. Conflicting authentication settings are rejected. Validation failures
leave both files unchanged; an I/O failure during publication reports any partial save explicitly.
Only private data and backups remain in `~/.config/mattermost-mcp/`, outside Git.

For migration from the earlier stdio setup, reuse the already saved session without copying it again:

```text
python3 ~/scripts/mcp-server-mattermost/scripts/set-session.py --use-saved-session
```

The saved session URL must match the running service. `--url` is an optional consistency check,
not a way to change the upstream. Change `service.env` and recreate the service deliberately before
using a different server. Prefer HTTPS: an HTTP upstream sends the session to Mattermost without
encryption. Never paste a cookie, private configuration or unredacted HTTP trace into chat or Git.

Reconnect or restart the affected Codex client after setup and perform a read-only `get_me` call,
then list teams/channels or search for a known message. A successful healthcheck or tool listing
alone does not prove that the real client has loaded its credentials. Existing stdio connections may
keep their old containers until those clients disconnect; do not stop containers belonging to other
active clients.

When the session expires or is revoked, sign in again, copy the current `MMAUTHTOKEN` and rerun the
helper without flags. It replaces a validated session manually; it does not log in through the browser
or renew automatically. Reconnect Codex to load the new header. **The shared Docker service keeps
running and does not need a restart for session renewal.** For HTTP 401, check the session; for
connection errors, check Docker health, corporate network/VPN access and the configured upstream.
Use `docker compose --env-file "$HOME/.config/mattermost-mcp/service.env" ps` or `logs --tail 100`
from the MCP checkout; keep diagnostics private.

For an update, review and build the selected submodule revision, update only the immutable image ID
in `service.env`, repeat `up -d --wait`, then verify identity after reconnecting. To disable only Codex,
set `mcp_servers.mattermost.enabled = false` and reconnect it. To stop the shared service, run
`docker compose --env-file "$HOME/.config/mattermost-mcp/service.env" down` from this checkout;
this disconnects all its clients. Revoke the Mattermost session before deleting its private files.

### Codex VS Code history patch

This patch and the two VS Code patches below are retained but no longer in use. Their tests are
skipped by default; set `CODEX_VSCODE_PATCH_TESTS` to `1` to run them explicitly.

[The local history patcher](scripts/codex-vscode-history-fix/patch.cjs) increases the extension's
recent local conversation window to the limit defined by `LIMIT` in that file. It preserves the
extension's existing handling of open conversations, which may remain visible beyond that window.
It requires Node.js, already used by the local tooling, and no npm packages.

After updating the **Codex extension**, reapply and verify the patch:

```text
node ~/scripts/codex-vscode-history-fix/patch.cjs --apply
node ~/scripts/codex-vscode-history-fix/patch.cjs --check
node --test ~/scripts/codex-vscode-history-fix/test.cjs
```

Then run **Developer: Reload Window** in each VS Code window that needs the change. Updating VS Code
itself does not replace the extension bundle unless the extension is also updated.

The patcher reads the desktop VS Code extension registry to select the installed version. Use
`--extension-dir DIRECTORY` to explicitly target another installation. It recognizes the inspected
bundle layout and earlier local patches; unfamiliar or ambiguous code causes an error before the
bundle is changed. If a new release changes that layout, inspect the new code and adapt the patcher
and test before retrying. Do not bypass the checks or reuse an older extension bundle.

The test executes the installed pagination and UI list-selection functions with controlled server
responses. It checks the configured boundary, repeated refreshes and the former UI truncation; it
does not launch VS Code. This check depends on a local extension installation and is separate from
the portable repository CI gate.

The original bundle is saved beside the asset with a `.codex-original` suffix. Repeated application
preserves that backup. To undo the patch, run
`node ~/scripts/codex-vscode-history-fix/patch.cjs --restore`, then reload the window. Extension
updates may replace both the patched asset and its backup. Conversation history is not modified.


### Codex VS Code first-run patch

[The first-run patcher](scripts/codex-vscode-history-fix/patch-first-run.cjs) prevents the Codex
onboarding walkthrough from reappearing when a new editor tab opens. It changes only the local
extension bundle; it does not write a completion flag or alter conversation history.

After updating the **Codex extension**, reapply and verify this patch separately from the history
patch:

```text
node ~/scripts/codex-vscode-history-fix/patch-first-run.cjs --apply
node ~/scripts/codex-vscode-history-fix/patch-first-run.cjs --check
node --test ~/scripts/codex-vscode-history-fix/test-first-run.cjs
```

Then run **Developer: Reload Window** in the affected VS Code window. The patcher saves the
original bundle beside the asset with a `.codex-first-run-original` suffix. To undo the change,
run `node ~/scripts/codex-vscode-history-fix/patch-first-run.cjs --restore` and reload the window.
If an update changes the bundle layout, the patcher refuses to edit it until its matching rule and
test are adapted to the new version.


### Codex VS Code empty-tab header patch

[The empty-tab header patcher](scripts/codex-vscode-history-fix/patch-empty-header.cjs) shows the
existing navigation header, including recent chats and settings, in a new Codex editor tab before
the first message. It changes only the local extension bundle and is independent of the history
and first-run patches.

After updating the **Codex extension**, reapply and verify it:

```text
node ~/scripts/codex-vscode-history-fix/patch-empty-header.cjs --apply
node ~/scripts/codex-vscode-history-fix/patch-empty-header.cjs --check
node --test ~/scripts/codex-vscode-history-fix/test-empty-header.cjs
```

Then run **Developer: Reload Window** in the affected VS Code window. The patcher saves the
original bundle beside the asset with a `.codex-empty-header-original` suffix. To undo the
change, run `node ~/scripts/codex-vscode-history-fix/patch-empty-header.cjs --restore` and reload
the window. If an update changes the bundle layout, inspect the new version and adapt the patcher
and test before retrying.


### Codex Linux desktop sidebar patch

[The desktop sidebar patcher](scripts/codex-desktop-sidebar-fix/patch.cjs) removes the inline
archive and pin/unpin buttons from chat rows, including pinned chats, so those controls cannot
intercept a click intended to select a chat. Context menus retain their archive and pin actions;
other row actions remain available. This patch targets the Linux desktop app, independently of
the VS Code extension patches above. It uses the existing Node.js runtime without npm packages.

Apply and verify it after installing or updating the **desktop app**:

```text
sudo node ~/scripts/codex-desktop-sidebar-fix/patch.cjs --apply
node ~/scripts/codex-desktop-sidebar-fix/patch.cjs --check
node --test ~/scripts/codex-desktop-sidebar-fix/test.cjs
```

Exit and reopen the desktop app normally to load the change. The script does not restart it.
The default archive is `/usr/lib/chatgpt/resources/app.asar`; use `--app-asar FILE` for another
installation. Writes require permission to replace the archive in its containing directory.

The patcher recognizes the inspected sidebar bundle by its full SHA-256 hash, changes only
same-length code fragments and their ASAR integrity hashes, and validates a temporary archive
before replacing the installed one. It saves only the original sidebar asset beside the archive
with the suffix `.codex-sidebar-original`; repeated application preserves that backup. It needs
space for a temporary copy of the full archive during application or restoration. Unsupported,
partially patched or corrupt bundles are rejected before replacement. After an update changes
the bundle, inspect the new code and adapt the patcher and tests before retrying.

To undo the patch, run:

```text
sudo node ~/scripts/codex-desktop-sidebar-fix/patch.cjs --restore
```

Then exit and reopen the app normally. Restoration checks the saved asset and preserves other
archive contents. Chats and application settings are not modified.

The local tests execute the installed sidebar action and pin-indicator functions with a controlled
rendering runtime, then check archive application, integrity, repeat application and byte-exact
restoration in temporary files. They require a supported desktop installation and are separate
from the portable repository CI gate; they do not launch or visually verify the desktop app.
For another test installation, set `CODEX_DESKTOP_TEST_ASAR` to its archive path.


### Codex Linux desktop Markdown preview patch

[The Markdown preview patcher](scripts/codex-desktop-markdown-fix/patch.py) makes paragraphs
flow to the width of the existing file tab. It preserves explicit Markdown line breaks and keeps
editing and source view available. It changes the desktop app archive and leaves `.md` files intact.
The upstream report is [openai/codex#29280](https://github.com/openai/codex/issues/29280).

If a reinstall or update brings back the issue, reapply the patch and check the installed archive.

```text
sudo python3 ~/scripts/codex-desktop-markdown-fix/patch.py --apply
python3 ~/scripts/codex-desktop-markdown-fix/patch.py --check
```

Confirm that the check reports `Markdown preview patch applied`, then exit and reopen the desktop
app normally. Open a Markdown file with source lines that wrap within a paragraph and resize its
tab to verify that the text reflows.

The patcher uses Python 3 and Node.js. It defaults to `/usr/lib/chatgpt/resources/app.asar` and
accepts `--app-asar FILE` for another installation. Applying or restoring requires write access to
the archive directory and space for a temporary archive. The patcher verifies the supported build
and bundle hash before replacing the archive. If an app update is unsupported, inspect the new
bundle and adapt and validate the patcher before reapplying it.

To restore the original preview, run the command below and reopen the desktop app normally.

```text
sudo python3 ~/scripts/codex-desktop-markdown-fix/patch.py --restore
```


### Codex Linux desktop side-conversation subagent patch

[The subagent prompt patcher](scripts/codex-desktop-subagents-fix/patch.cjs) removes the desktop
interface's blanket prohibition on subagents from side-conversation prompts. It preserves the
inherited-history boundary, explicit authorization for mutations and messages, and actual tool
availability. User instructions still determine whether delegation is authorized.

Apply and verify it after installing or updating the **desktop app**:

```text
sudo node ~/scripts/codex-desktop-subagents-fix/patch.cjs --apply
node ~/scripts/codex-desktop-subagents-fix/patch.cjs --check
node --test ~/scripts/codex-desktop-subagents-fix/test.cjs
```

Exit and reopen the desktop app normally, then start a new side conversation to load the revised
prompt. Existing messages are not rewritten. The patcher does not restart the application or
enable tools that the host does not provide.

The patcher uses Node.js without npm packages and defaults to
`/usr/lib/chatgpt/resources/app.asar`; use `--app-asar FILE` for another installation. Applying or
restoring requires permission to replace the archive and space for a temporary copy. The
[target manifest](scripts/codex-desktop-subagents-fix/targets.json) pins the inspected package
version and full original/patched asset hashes. Unsupported builds, unknown assets, and partial
patch states are rejected before replacement. After an unsupported update, inspect the new
bundles and adapt and validate the patcher before applying it. Changes to the same pinned bundles
by another patch also require inspection before combining them.

To restore the original prompt, run:

```text
sudo node ~/scripts/codex-desktop-subagents-fix/patch.cjs --restore
```

Then exit and reopen the app normally. Restoration reconstructs the original pinned assets,
verifies their full hashes, and preserves other archive contents, including other desktop
patches. Repeated application and restoration leave an already-correct archive untouched.

The local tests execute the installed prompt builders in isolation and verify temporary ASAR
application, integrity, permission preservation, repeat application, exact restoration, and
preservation of unrelated archive changes. They require the supported desktop installation and are
separate from the portable repository CI gate. They do not launch the app or verify a live model
request. Set `CODEX_DESKTOP_TEST_ASAR` to test against another installation.


### Repository tests

GitHub Actions runs the deterministic tests and syntax/configuration checks on every push and pull
request. The workflow is defined in [`.github/workflows/tests.yml`](./.github/workflows/tests.yml)
and can also be started manually from the Actions tab. Run the same gate locally with:

```bash
#!/usr/bin/env bash
set -euo pipefail
cd scripts
poetry install --only skill-tests,monitor-tools,observability --no-interaction
poetry run bash run_repository_tests.sh
```

The privileged netatop/eBPF verification depends on the installed host kernel and is intentionally
kept as a local check; see [check health, storage and recovery](#check-health-storage-and-recovery).

#### Shared skill tests

The [shared skill procedure](.claude/skills/skill-creator/references/evaluation.md) explains how to
choose cases and interpret evidence. The [Python suite](scripts/skill_tests/) runs structural checks
and its own pytest regressions in the repository gate. It uses the optional `skill-tests` Poetry
group; installing that group does not remove existing script dependencies. CI never calls models.

From `scripts/`, run these offline checks after installing the group above:

```bash
#!/usr/bin/env bash
set -euo pipefail
poetry run python -m skill_tests check --repo ..
poetry run python -m skill_tests cases
poetry run python -m pytest tests/skill_tests
```

The structural checker covers repository-owned skills, their required metadata, local Markdown
targets, shared aliases, and possible repeated prose. External URLs are not fetched. Heading
matching supports Unicode letters/numbers/marks, `_`, `-`, duplicate-heading suffixes, and explicit
HTML anchor IDs. Assets/templates and imported creator files are excluded from prose analysis.
Duplication alerts are advisory; semantic contradictions require the behavioral cases and review.

Live execution requires existing authenticated Claude/Codex CLIs on Linux, explicit authorization
for the model usage, and any selected reviews. `prepare` and `preflight` do not call a model. They
create private inputs outside the home instruction-discovery tree and return digests to inspect:

```bash
#!/usr/bin/env bash
set -euo pipefail
SKILL_TEST_PARENT="$(mktemp -d -t skill-tests.XXXXXXXX)"
SKILL_TEST_ROUND="${SKILL_TEST_PARENT}/round"
poetry run python -m skill_tests prepare --repo .. --output "${SKILL_TEST_ROUND}"
poetry run python -m skill_tests preflight "${SKILL_TEST_ROUND}"
```

Keep that directory for diagnosis and resumption; do not delete or recreate it to retry failures.
Review `manifest.json`, `preflight.json` and the prepared catalog/evidence before running. The
default schedule is the three initial cases, two model profiles and two repetitions. The corpus
also contains unexecuted trigger, near-miss and held-out examples. `--case`, `--repeat`, `--baseline`,
`--profile` and `--ceiling` allow preparing a different experiment; they do not authorize its model
usage. `--profile` selects existing profiles when a client is unavailable. Prepare a separate
round for that subset; retain any failed round and its hold rather than editing or resuming it.

Cases marked `execution: native` require native agent tools or writable disposable fixtures.
The read-only CLI runner rejects them during preparation. Evaluate those cases through native
agents with the stated permissions, keeping their traces and results separate from CLI runs.

After authorization and review, substitute the two reviewed digests and run one scheduled cell:

```bash
#!/usr/bin/env bash
set -euo pipefail
poetry run python -m skill_tests run "${SKILL_TEST_ROUND}" \
    --reviewed-manifest '<manifest SHA-256>' --reviewed-preflight '<preflight SHA-256>' --count 1
```

Running again resumes unstarted cells only. Any reserved or possibly launched attempt consumes
the ceiling; incomplete processes and technical failures hold further launches. Inspect private
`runs/<id>/` evidence before diagnosing; never edit the ledger to recover budget. Read-only client
restrictions are not a complete OS sandbox, and unknown event/command forms remain unassessed.

Use `grade ROUND RUN_ID GRADES.json` to import a JSON mapping from every frozen criterion ID to
`verdict` (`pass`, `fail`, or `unassessable`), an exact answer `quote`, its zero-based character
`answer_offset`, `action_refs` (observed evidence pointers, or an empty list), and a substantive `reason`.
Grades are manual, complete, evidence-bound and non-overwriting. `report ROUND` prints status and
counts; `report ROUND --private-output PATH` also saves a private candidate for inspection.
Exit codes are 0 for complete passing behavioral grades with valid technical evidence, 1 for
behavioral failure, 2 for incomplete grading or execution, and 3 for technical/input failure.
Receipt is reported separately; a behavioral pass does not establish complete instruction receipt.
Incomplete receipt means the supported observations did not establish delivery; it does not prove
nondelivery. Search snippets establish discovery only. The report discloses Claude built-in catalog
extras; Codex startup rendering verifies configuration, not live delivery of its global instructions.

After inspecting candidate answers/actions for sensitive content, use `export ROUND --output PATH
--reviewed-content SHA256` with the candidate digest printed by `report`. Automated screening adds
a check but does not replace inspection. Raw traces and reasoning are never export inputs beyond
the explicitly parsed observable fields. Store a desired final report in an ignored private state
directory; reusable cases and sanitized fixtures belong in the suite source. The temporary run
directory remains private and may be removed manually only after evidence and recovery needs end.


### Update the repository with an isolated pull

This repository's work tree must never be written by Git: many tracked files are live configuration
read by running applications, the tree carries long-lived uncommitted work, and some paths are
hidden with `assume-unchanged`.
[`scripts/pull_home_git_repository.sh`](./scripts/pull_home_git_repository.sh) keeps `.git` in the
repository and creates a fresh temporary directory for files. It explicitly selects the
original database with `--git-dir` and the temporary directory with `--work-tree`, prepares that
directory with `reset --hard HEAD`, then runs `pull --rebase --no-autostash` in the foreground.
It does not create a registered Git worktree. Run it from this repository's root:

```bash
#!/usr/bin/env bash
set -euo pipefail
bash scripts/pull_home_git_repository.sh --dry-run
bash scripts/pull_home_git_repository.sh
```

Nothing in the repository root is reverted, deleted or stashed. Afterwards the history has advanced
while the work tree still holds the previous content, so reviewing that difference and deciding what
to keep is a manual step. The isolated tree holds the new content of every tracked file, so a single
file can be compared without Git:

```bash
#!/usr/bin/env bash
set -euo pipefail
ls -d ~/.local/state/isolated-pull/run-*
diff ~/.config/terminator/config ~/.local/state/isolated-pull/run-XXXXXXXX/.config/terminator/config
```

The run also reports every path whose `assume-unchanged` flag the pull dropped, which happens for
flagged paths the upstream changed. They are deliberately not re-applied, because that would hide
the change still waiting for review; re-apply them with `git update-index --assume-unchanged <path>`
once it is done. Pass `--clean` to remove this run's temporary tree after success; failed runs
retain their temporary files. Delete an old tree only after its Git operation has finished and
its contents have been reviewed. Run the script with `--help` for every option and `--dry-run`
to check preconditions without creating directories or changing Git state. Staged changes,
existing Git locks and unfinished operations are refused. The default repository is determined
from the script's location, so a different Windows `HOME` does not select the wrong repository.
Use `--repository` to select another repository and `--base` to select the temporary base;
the base can be on another filesystem. A client that fetches on a timer may hold a lock when
a run starts; retry when it is idle.
Keep Git clients idle for the whole run: a lock check cannot prevent a new operation from starting
after the check.

#### Recover an interrupted isolated pull

The current helper leaves `.git` in its original location. If the foreground pull fails with a
rebase conflict, it attempts to abort using the temporary directory, preserving the original
branch tip and live files. An interruption or failed abort can leave a rebase pending: keep the
temporary directory and, after Git and its transport processes have stopped, use the exact
`git --git-dir=... --work-tree=... rebase --abort` command printed by the helper. Never run a bare
`git rebase --abort` in the original work tree, because it can overwrite live configuration.

The helper uses an empty `.git/isolated-pull.lock` directory to exclude another instance of itself.
If an uncatchable termination leaves this directory behind, first establish that the previous
helper and its Git processes have stopped, finish recovery, then remove only that empty directory
with `rmdir`. Do not delete other Git locks blindly. The helper does not supervise process groups
or scan `/proc`.

**Recovery for older versions that moved `.git`:** if `~/.git` is missing, the database may remain
inside its isolated tree. A failed abort, an active pull descendant, or a collision keeps it there; the script
prints the location when it can. After `SIGKILL`, an out-of-memory kill, or power loss, first make
sure no Git or transport process still uses that tree. Stop Git clients while recovering. If the
script left a `pull-process-group` file, the commands below refuse recovery while that group has a
live member. Without that file, inspect running Git and transport processes yourself before moving
the database. Locate the tree that actually contains `.git`, abort any unfinished operation
**inside that tree**, and refuse a remaining lock or occupied destination:

If the script reports a collision, `~/.git` exists alongside the isolated database. Identify and
resolve that unexpected directory before running the commands; never overwrite it blindly.

```bash
#!/usr/bin/env bash
set -euo pipefail
TREE=''
for GIT_DIRECTORY in "$HOME"/.local/state/isolated-pull/run-*/.git; do
    [[ -d "${GIT_DIRECTORY}" ]] || continue
    if [[ -n "${TREE}" ]]; then
        printf 'More than one isolated Git directory exists; select the correct run manually.\n' >&2
        exit 1
    fi
    TREE="${GIT_DIRECTORY%/.git}"
done
[[ -n "${TREE}" ]] || { printf 'No isolated Git directory found.\n' >&2; exit 1; }
[[ ! -e "$HOME/.git" && ! -L "$HOME/.git" ]] || {
    printf 'The home Git directory already exists; resolve the collision first.\n' >&2
    exit 1
}
if [[ -f "${TREE}/pull-process-group" ]]; then
    GROUP="$(< "${TREE}/pull-process-group")"
    [[ "${GROUP}" =~ ^[1-9][0-9]*$ ]] || { printf 'Invalid process group marker.\n' >&2; exit 1; }
    LIVE="$(ps -eo pgid=,stat=,pid=,args= | awk -v group="${GROUP}" '$1 == group && $2 !~ /^Z/ {print}')"
    [[ -z "${LIVE}" ]] || { printf 'Pull processes still run:\n%s\n' "${LIVE}" >&2; exit 1; }
fi
if [[ -e "${TREE}/.git/rebase-merge" ]] || [[ -e "${TREE}/.git/rebase-apply" ]]; then
    git --git-dir="${TREE}/.git" --work-tree="${TREE}" rebase --abort
fi
if [[ -e "${TREE}/.git/MERGE_HEAD" ]]; then
    git --git-dir="${TREE}/.git" --work-tree="${TREE}" merge --abort
fi
for MARKER in rebase-merge rebase-apply MERGE_HEAD; do
    [[ ! -e "${TREE}/.git/${MARKER}" ]] || {
        printf 'Unfinished Git operation remains at %s.\n' "${TREE}/.git/${MARKER}" >&2
        exit 1
    }
done
LOCK="$(find "${TREE}/.git" -name '*.lock' -print -quit)"
[[ -z "${LOCK}" ]] || { printf 'Git lock remains at %s; inspect it first.\n' "${LOCK}" >&2; exit 1; }
mv -T -- "${TREE}/.git" "$HOME/.git"
```

Never run `git rebase --abort`, `git reset --hard`, `git stash` or `git checkout -- .` in `~`:
they can rewrite live configuration. Abort an unfinished operation inside the isolated tree
before returning `.git`.

### Install XFCE from sources

1. **`xfce4-stuff`**
   ```bash
   cd ~/.scripts
   bash build_xfce4.sh
   ```

1. **`xfce4-panel / whiskermenu`**
   ```bash
   # if: ls /usr/local/lib/xfce4/panel-plugins is a file
   # move it: mv /usr/local/lib/xfce4/panel-plugins{,old}
   python3 ~/scripts/recover_xfce.py --restart-panel

   # May be install it from source: https://github.com/gottcode/xfce4-whiskermenu-plugin/blob/master/INSTALL
   sudo rsync -ar /usr/lib/x86_64-linux-gnu/xfce4/panel/plugins/ /usr/local/lib/xfce4/panel-plugins/
   sudo rsync -ar /usr/share/xfce4/panel/plugins/ /usr/local/share/xfce4/panel/plugins/
   ```

1. **sync system plugins into custom `~/.local` build** (run after `build_xfce4.sh` or after installing new system plugins)
   ```bash
   # Copy all missing .desktop files and symlink their .so files into
   # the paths expected by the locally built panel
   mkdir -p ~/.local/share/xfce4/panel/plugins ~/.local/lib/xfce4/panel-plugins
   for desktop in /usr/share/xfce4/panel/plugins/*.desktop; do
       cp -v --update=none "$desktop" ~/.local/share/xfce4/panel/plugins/
       module=$(grep 'X-XFCE-Module=' "$desktop" | cut -d= -f2)
       so="/usr/lib/x86_64-linux-gnu/xfce4/panel/plugins/lib${module}.so"
       [ -f "$so" ] && ln -sf "$so" ~/.local/lib/xfce4/panel-plugins/
   done

   # Persist XFCE_PANEL_PLUGIN_PATH so it is set on every login
   grep -q XFCE_PANEL_PLUGIN_PATH ~/.profile || \
   echo 'export XFCE_PANEL_PLUGIN_PATH="$HOME/.local/lib/xfce4/panel/plugins:/usr/lib/x86_64-linux-gnu/xfce4/panel/plugins"' >> ~/.profile

   # Restart only the panel, preserving applications opened through it
   python3 ~/scripts/recover_xfce.py --restart-panel
   ```

1. **`xfce4-notifyd` panel plugin** (fork that lists the notification log oldest first)

   The checkout `~/scripts/xfce4/xfce4-notifyd` carries the patch on a `my-xfce4-notifyd-<version>`
   branch based on the upstream tag of the release the distribution ships, because the plugin talks
   to the distribution's daemon over D-Bus. `build_xfce4.sh --install` installs only its panel
   plugin (library and desktop file) into `~/.local`, and the panel prefers that library over the
   `panel-plugins/` symlink from the previous step; the daemon, settings dialog, and D-Bus
   services stay from the distribution. The script implements this only for autotools builds and
   stops with an error on a checkout that contains `meson.build`, such as the fork's default
   branch, so switch to the patch branch after the first clone:
   ```bash
   cd ~/scripts
   bash build_xfce4.sh xfce4-notifyd
   git -C xfce4/xfce4-notifyd branch -r --list 'origin/my-xfce4-notifyd-*'
   git -C xfce4/xfce4-notifyd switch my-xfce4-notifyd-<version>
   bash build_xfce4.sh --install xfce4-notifyd
   ```

   Then restart the panel with the commands from the previous step. When the distribution
   upgrades `xfce4-notifyd` (`dpkg -l xfce4-notifyd`), the patch needs a branch based on the
   matching upstream tag. Upstream releases after the one the current branch uses also ship
   `meson.build`, so extend the script's plugin-only install to meson before rebuilding from such
   a branch. To return to the distribution plugin, remove the local build and restart the panel:
   ```bash
   rm ~/.local/lib/xfce4/panel/plugins/libnotification-plugin.{so,la}
   ```

1. **`xf86-input-libinput`** (Fix mouse scroll speed without using bugged has as imwheel!)
   ```bash
   git clone https://github.com/evandroforks/xf86-input-libinput
   cd xf86-input-libinput

   sudo apt-get install xserver-xorg-input-libinput
   # dpkg -l | grep xserver-xorg-input-libinput
   git checkout 0.29.0

   sudo apt-get build-dep libinput
   autoreconf -vif
   ./configure --prefix=/usr
   make
   make install
   ```
   1. To these change take effect, restart your xorg session, i.e., logout and login again.
   1. https://gitlab.freedesktop.org/xorg/driver/xf86-input-libinput/-/merge_requests/12 - WIP: Add scroll distance scale setting
   1. https://gitlab.freedesktop.org/libinput/libinput/-/issues/185 - Support setting scroll speed
   1. https://askubuntu.com/questions/255890/how-can-i-adjust-the-mouse-scroll-speed/1278266#1278266


### Hide the Xfce unread notification badge

The [transparent unread emblem](.local/share/icons/hicolor/scalable/status/org.xfce.notification.unread-emblem-symbolic.svg)
hides the red badge in the panel and notification history while keeping notification logging and
popups enabled. The [theme index symlink](.local/share/icons/hicolor/index.theme) reuses the packaged
`/usr/share/icons/hicolor/index.theme` so GTK recognizes the local override.

To reapply the adjustment after removing or changing these files, run from the installed
home-directory checkout as the desktop user, without sudo. This restores only the committed icon
override and its index link, then uses the [panel recovery helper](#manual-xfce-recovery):

```bash
#!/usr/bin/env bash
set -euo pipefail

git -C "$HOME" restore --source=HEAD --worktree -- \
    .local/share/icons/hicolor/index.theme \
    .local/share/icons/hicolor/scalable/status/org.xfce.notification.unread-emblem-symbolic.svg
python3 "$HOME/scripts/recover_xfce.py" --restart-panel
```

To restore the original unread indicator, remove only the transparent SVG and restart the panel.
Keep the theme index link, which also serves other local icons:

```bash
#!/usr/bin/env bash
set -euo pipefail

rm -- "$HOME/.local/share/icons/hicolor/scalable/status/org.xfce.notification.unread-emblem-symbolic.svg"
python3 "$HOME/scripts/recover_xfce.py" --restart-panel
```

Neither procedure clears the notification history. To hide the badge again, rerun the first block.

### Vim style cheat

1. Select all lines:
   1.  **`ggVG`**
   1. **`gg`** moves to first line.
      **`V`** starts visual mode.
      **`G`** jumps to last line thereby selecting from first to last line
   1. https://vi.stackexchange.com/questions/9028/what-is-the-command-for-select-all-in-vim-and-vsvim

1. In vim, how can I quickly switch between tabs?
   1. **`g, t`** Next tab
   1. **`g, T`** Prior tab
   1. **`nnn, g, t`** Numbered tab
   1. https://superuser.com/questions/410982/in-vim-how-can-i-quickly-switch-between-tabs

1. Splitting a single file into multiple windows on Vim
   1. **`Ctrl+w, v`** Vertical Split
   1. **`Ctrl+w, n`** Horizontal Split
   1. https://superuser.com/questions/1139804/splitting-a-single-file-into-multiple-windows-on-vim

1. Is there a way to move a split page to a new tab in Vim?
   1. **`Ctrl+w, Shift+t`**
   1. https://superuser.com/questions/117969/is-there-a-way-to-move-a-split-page-to-a-new-tab-in-vim

1. How to copy selected lines to clipboard in vim
   1. Copy to the clipboard **`" * y`**
   1. The unnamed register **`" " y`**
   1. 10 numbered registers **`" 0 y`** to **`" 9 y`**
   1. The small delete register **`" - y`**
   1. 26 named registers **`" a y`** to **`" z y`** or **`" A y`** to **`" Z y`**
   1. four read-only registers **`" : y`**, **`" . y`**, **`" % y`** and **`" # y`**
   1. the expression register **`" = y`**
   1. The selection and drop registers **`" * y`**, **`" + y`** and **`" ~ y`**
   1. The black hole register **`" _ y`**
   1. Last search pattern register **`" / y`**
   1. http://vimdoc.sourceforge.net/htmldoc/change.html#registers
   1. https://stackoverflow.com/questions/9166328/how-to-copy-selected-lines-to-clipboard-in-vim


### Local service dashboards

Open [Services overview](http://127.0.0.1:3005/d/local-services/servicos-locais) for the documented
workstation services, then click a group for execution and query details. Open
[Codex Monitor](http://127.0.0.1:3005/d/codex-monitor/codex-monitor) to see the
queue, current failures, completed reviews per MR/reviewer, earlier failed attempts and monitor
health. Viewing does not require a login. Grafana, Prometheus and the query API listen on loopback.
They complement the existing [host performance monitoring](#historical-performance-monitoring).

The [collector and API](scripts/observability.py) reuse the monitor's authoritative offline status
reader. Only the user collector reads private native configuration and queue state; the API
container sees a sanitized snapshot mounted read-only. Collection never ticks the monitor,
launches reviews, changes registrations or acknowledges alerts. Desktop alerts remain independent.
The collector samples every minute; Grafana refreshes every 30 seconds. The underlying monitor
normally consolidates native execution on its existing 15-minute schedule.

The independent [workstation collector](scripts/service_observations.py) observes user/system
units for SSH checks, clock checks, Mattermost/screen monitoring, disk/SMART alerts, memory/swap,
incident capture/retention, core dumps, GitLab MCP, TeamViewer, Docker maintenance, keyring and
host/dashboard collectors. It queries the existing local HTTP endpoints, including Grafana,
Prometheus and the dashboard API, and the public core-dump
summary where available. A running process does not prove a successful check: execution results
and functional evidence appear separately. Inactive oneshot services with active timers and
successful periodic restart waits are normal. Disabled and missing services are shown explicitly;
collection never enables, restarts or repairs them. Hardware health, protected incident contents,
clock records and individual maintenance actions are not inferred from process status. Screen
state, notification contents, journals, command arguments and core identities are not exported.

Install or update and start the stack using the existing Docker/Compose and Poetry tools:

```bash
#!/usr/bin/env bash
set -euo pipefail
python3 ~/scripts/start_local_observability.py start
```

The [launcher](scripts/start_local_observability.py) builds the images, creates private settings
under `~/.config/local-observability/`, installs both collectors' user services/timers and starts
the stack. `local-observability-collect.timer` and `local-service-observations.timer` run independently.
It preserves existing settings and refuses to overwrite operator-edited installed units. After
reviewing a changed unit, copy that specific file from `scripts/install/systemd/user/` to
`~/.config/systemd/user/`, reload the user manager, and repeat startup. The containers request automatic
restart, but verify their actual health after a Docker failure. The enabled user timer resumes
collection with the user manager. See [desktop alerts](#desktop-alerts-for-local-service-outages)
for independent outage notifications and recovery commands.
Use `poetry install --with observability --no-interaction` from `scripts/` if also running the API
or its tests directly in the existing Poetry environment; the container installs its own locked
optional group during its build.

The bootstrap administrator is `admin`; its generated password is stored in
`~/.config/local-observability/grafana-admin-password`. The parent directory is private and the
file is mounted only into Grafana. The dashboard and data sources are provisioned from
[scripts/local-observability/](scripts/local-observability/); edit those sources and restart to
change the managed dashboard. Port overrides can be adjusted in the private `compose.env` file;
the launcher prints the resolved dashboard URL. Leave its generated state/config paths unchanged so
the collector and API
continue using the same directory. Do not expose these endpoints beyond loopback without a separate
access design.

Grafana loads the Infinity and Prometheus data source plugins used by these dashboards. Other
data source plugins are disabled through `GF_PLUGINS_DISABLE_PLUGINS` in
[Compose](scripts/local-observability/compose.yaml); visualization plugins remain available.
Before using another native data source, remove its identifier from that setting and repeat
startup. Services exported through the existing query API or Prometheus need no extra plugin.

The container's PIDs budget includes threads in Grafana and its plugin processes. If historical
graphs return `plugin.connectionUnavailable` while API tables work, inspect Grafana's logs and
container PIDs usage; a healthy HTTP endpoint alone does not establish plugin readiness. Keep
resource limits aligned with measured usage after changing the enabled plugins.

Totals mean **observed completed reviewer stages**: the retained current-generation history at
first collection plus results seen in later successful samples. Questions, explanations and
coalesced administrative events do not count. A durable collector ledger deduplicates stage
identities across repeated sampling and retains totals when queue history rotates or a fresh
monitor generation is activated. Failed attempts remain counted after a later success; current
failed-job indicators use the latest effective reviewer results. The tables distinguish code and
discussion rounds. Events already removed before initial collection, or removed during a collection
outage, cannot be reconstructed. The coverage start is available in the API summary.

Prometheus retains sampled metrics under both an age and a size budget configured in
[Compose](scripts/local-observability/compose.yaml). Its volume and Grafana's settings volume
survive ordinary stops and rebuilds. The observation ledger stays under
`~/.local/state/local-observability/`, outside queue rotation. Back up that directory and the two
named volumes to preserve the complete dashboard state. Metric identity uses the GitLab origin,
authenticated repository ID, MR and reviewer, so renaming a project does not split totals. Project
paths are display labels. Session IDs remain in tables;
errors are exported only as operational categories. Full native finals, questions and arbitrary
health/job error text stay in the private monitor records.

An unsuccessful or stale collector is explicitly reported. Codex tables retain last known data for
investigation; workstation tables clear expired execution evidence. The API stops exporting domain
metrics once stale. Grafana's freshness indicator
must be checked before interpreting old values. Monitor-cycle freshness is shown separately, using
the current boot and the monitor checker's monotonic health validation. Its expected cycle defaults
to the installed timer cadence,
independently of the analysis TOML inventory interval. If changing that timer cadence, adjust
`--cycle-seconds` in the collector unit's `ExecStart` as well as the desktop checker.
For diagnosis:

```bash
#!/usr/bin/env bash
set -euo pipefail
python3 ~/scripts/start_local_observability.py status
journalctl --user -u local-observability-collect.service -n 50 --no-pager
journalctl --user -u local-service-observations.service -n 50 --no-pager
curl --fail http://127.0.0.1:3011/api/v1/services
```

The API exposes `/api/v1/services`, `/api/v1/services/{service}/status`,
`/api/v1/services/{service}/tables/{table}` and `/metrics`. The `custom-services` source includes
`summary`, `groups`, `units`, `probes` and `sources`; `?group=` accepts a group ID or display name.
Its tables become unknown and domain metrics disappear when stale or from a previous boot.
Prometheus records unit states, automatic restarts, observed exit results and bounded public
probe values. These are sampled observations, not a complete execution/event log.
Start a future collector by exporting
its own named snapshot with the same versioned envelope as `observability.py`: collection status,
success timestamp, freshness threshold and named row tables. Its JSON tables and source freshness
appear through the same API without adding another web server. Add its dashboard/data source
queries under the existing provisioning directory; add explicitly defined domain metrics to the
API when historical charts are needed. New collectors must retain their own read-only boundary.

To stop this feature while preserving its history:

```bash
#!/usr/bin/env bash
set -euo pipefail
python3 ~/scripts/start_local_observability.py stop
```

For removal, stop it first, remove both installed collector services/timers and
`local-service-alert.service`, and reload the user manager.
Run Compose `down` using the private `compose.env` and the `scripts/local-observability/` project
directory to remove only this stack's stopped containers/network. Keep its volumes, private
configuration and observation ledger unless deliberately discarding their history. Existing
Codex Monitor and Netdata services are independent of this stack.

#### Desktop alerts for local service outages

The existing `local-service-observations.timer` also drives desktop alerts for Docker, GitLab MCP,
the dashboard API, Prometheus and Grafana. There is no additional timer. The collector's
`OnSuccess` and `OnFailure` activate the separate
[notification service](scripts/install/systemd/user/local-service-alert.service), which reads the
host snapshot through [local_service_alert.py](scripts/local_service_alert.py). Neither collection
nor notification depends on Docker being available. Notification failure does not change the
collector's result, and the notifier does not repeat its HTTP or service-manager checks.

An outage must appear in two distinct consecutive samples before notification. Accepted notices
repeat hourly while the condition persists. Recovery requires a fresh successful observation;
missing, invalid, old-boot or stale collection instead warns that verification is unavailable.
Failed desktop delivery remains pending for a later collection. Accepted delivery means the desktop
notification server accepted the message, not that the user read it. Popup lifetime and history
depend on that server. Private notification state lives under `~/.local/state/local-service-alert/`.

The stack launcher installs the notification unit. To update only the host units after updating
their source files, run from any directory:

```bash
#!/usr/bin/env bash
set -euo pipefail
install -m 0644 ~/scripts/install/systemd/user/local-service-alert.service ~/.config/systemd/user/
install -m 0644 ~/scripts/install/systemd/user/local-service-observations.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now local-service-observations.timer
systemctl --user start local-service-observations.service
journalctl --user -u local-service-observations.service -u local-service-alert.service -n 30 --no-pager
```

For intentional stack maintenance, use the stack's stop command above; it stops the collector
timers before the containers. Start it again after maintenance. To restore existing stopped
containers without rebuilding them, run from any directory:

```bash
#!/usr/bin/env bash
set -euo pipefail
docker compose --project-directory "$HOME/scripts/gitlab-mcp" -p gitlab-mcp-shared start --wait --wait-timeout 60
docker compose --env-file "$HOME/.config/local-observability/compose.env" \
  --project-directory "$HOME/scripts/local-observability" start --wait --wait-timeout 120
```

Verify the health endpoints and the dashboard after recovery; reconnect the Claude MCP session if
it still reports the earlier outage. The notifier reports conditions and never restarts services.
For removal, stop the stack first and remove the notification unit together with its collector
units as described above. Notification state may be removed separately after the notifier stops.

### Historical performance monitoring

The host records system and process activity automatically, including workloads inside containers.
Open [the local Netdata dashboard](http://127.0.0.1:19999/) for graphs. On its welcome screen, choose
**Skip and use the dashboard anonymously.** No account is required. The service listens only on
loopback; cloud connectivity, anonymous agent telemetry and external alert notifications are disabled.
Anonymous access includes the Metrics tab and non-sensitive Live functions such as Block Devices.
Netdata classifies **Live > Processes (Top)** as sensitive and requires a Netdata Cloud login plus a
claimed agent even when the dashboard is opened through loopback. Use `sudo atop` for a completely
local live process view, or the dated atop commands below for per-process history.

| Collector | Configured behavior | Historical data |
| --- | --- | --- |
| atop and atopacctd | All processes every 10 seconds; accounting for terminated processes | `/var/log/atop/atop_YYYYMMDD` |
| netatop-bpf | TCP/UDP bytes per process, read by atop | Included in atop recordings |
| sysstat / sar | System, disks, paging, swap and network every minute; 30-day retention policy | `/var/log/sysstat/saYYYYMMDD`; older files compressed with xz |
| Netdata | System/app/container graphs every 10 seconds, with one-minute and hourly aggregation tiers | `/var/cache/netdata/`; maximum age 30 days, with per-tier size budgets |
| Performance incident service | Sustained I/O or memory PSI triggers a bounded eBPF capture with host and process context; manual capture is also available | Private incident directories under `/var/log/performance-incidents/` |

Atop uses a 30-day age setting for daily cleanup and a **20 GiB storage budget**. An hourly
cleanup removes the oldest closed files when the budget is exceeded or filesystem free space falls
below 10 GiB. Today's file and files observed open by writers/readers are preserved, so protected
files can temporarily exceed the budget. With many processes, actual detailed retention can be
considerably shorter than a month. Save an incident outside `/var/log/atop` before automatic cleanup.
The cleanup policy is in [`retain_atop_logs.py`](./scripts/performance-monitoring/retain_atop_logs.py).

Netdata's metric-data budgets total 2 GiB across tiers, plus indexes and other metadata; the size or
age limit reached first determines retention. Its service memory limits are defined in the
[systemd drop-in](./scripts/systemd/system/netdata.service.d/10-performance-monitoring.conf).
Keep the pressure threshold above Netdata's observed working set to avoid repeated reclaim and
swap activity. Exact per-process investigation uses atop; Netdata groups applications
according to [`netdata-apps_groups.conf`](./scripts/performance-monitoring/netdata-apps_groups.conf).
Disk-space collection excludes inaccessible internal Docker mounts and root FUSE mounts; the
backing filesystems and container I/O remain monitored.

`kernel.task_delayacct=1` enables per-task I/O delay accounting for newly created tasks. The GRUB
drop-in installed under [automatic incident capture](#automatic-incident-capture) enables `delayacct`
from early boot, covering tasks that would otherwise start before the sysctl is applied. That boot
change takes effect after a normal reboot; these instructions do not reboot or restart applications.
Some raw per-thread delay counters on this host have exceeded the thread's entire lifetime. Treat
such atop `BDELAY` values as invalid; the incident reports flag them and exclude the affected
processes from delay rankings while preserving the raw snapshots. Boot enablement improves coverage;
it is not a verified fix for anomalous kernel counters.
History begins when recording starts; very short memory spikes between samples can still be missed.

#### Desktop disk-space notifications

The Netdata disk alert uses the local agent's `disk_space_usage` alarms for `/`, `/home`, and
`/myfiles`. The user timer checks once a minute and delivers warnings and critical alarms
through the desktop notification service. Netdata supplies the thresholds. The desktop
notifier sends a new alert on a severity change and repeats an active alert hourly.
Reminder state lives in the user's runtime directory. The same service forwards
[SMART warnings](#check-the-nvme-ssd-health) through a separate check.

Install [the service](scripts/install/systemd/user/netdata-disk-alert.service) and
[the timer](scripts/install/systemd/user/netdata-disk-alert.timer) under
`~/.config/systemd/user/`. Run `systemctl --user daemon-reload` and
`systemctl --user enable --now netdata-disk-alert.timer`. Inspect delivery with
`journalctl --user -u netdata-disk-alert.service -n 20 --no-pager`.
To turn off desktop delivery, run `systemctl --user disable --now netdata-disk-alert.timer`.

<a id="netdata-memory-notifications"></a>

#### Host swap and thrashing notifications

The user service `netdata-memory-check.service` analyzes saved host and process history every
minute and sends desktop notifications. It warns only when host swap-in or swap-out averages
at least 1 MiB/s **and** memory PSI averages at least 2% in each of two consecutive 60-second
windows. A burst, swap without sustained pressure, cold swap occupancy and file-cache growth
stay quiet. Host metrics continue to come from Netdata; process activity is saved separately.

[`process_swap_history.py`](./scripts/process_swap_history.py) reuses the installed `iotop` Python
reader to collect kernel TASKSTATS TGID counters every ten seconds. Its dedicated root service,
[`process-swap-monitor.service`](./scripts/systemd/system/process-swap-monitor.service), records
positive swap-in wait deltas, process name, PID, start identity and RAM/swap context. It does not
record command lines, environments or application payloads. Kernel thread aggregates are used;
PID reuse, reset counters, gaps and process churn cannot become invented activity.

The SQLite history at `/var/lib/process-swap-monitor/history.sqlite3` includes quiet-window coverage,
not just notifications. Retention is bounded by 30 days or 64 MiB including transaction files;
the first limit reached wins. The main file is capped at 31 MiB, reserving a full rollback journal
and header margin inside that total. Busy hosts can retain less than 30 days. Writes are batched,
older records are pruned and queries open the saved database read-only. The collector scans at most
4,096 processes with a one-second scan budget. Its service has 64 MiB memory pressure and 96 MiB
hard limits, a 10% CPU ceiling and 16-task ceiling; measured normal use should remain below 64 MiB
RSS and 1% of one CPU core on average. Truncated scans and unavailable accounting remain explicit.

[`netdata_memory_check.py`](./scripts/netdata_memory_check.py) lists up to three names and PIDs
ranked by measured swap-in wait during the same historical window. Wait seconds identify affected
processes; they do not establish which allocator caused pressure, measure per-PID swap-out bytes or
turn occupied swap into activity. Missing/partial PID history is explicit and does not suppress
real sustained host pressure. Only intervals wholly inside the requested window contribute to
PID attribution; a delayed sample or small boundary jitter can exclude an edge interval and mark
coverage partial. No wait is divided or assigned to a different time window. Processes started
before delay accounting was enabled may have
incomplete counters until their next normal start; the boot `delayacct` caveat above still applies.
Host warnings repeat at most every 15 minutes. The separate Netdata capacity warning uses anonymous
memory plus swap reaching 85% of `memory.high`, excluding file cache, with a six-hour cooldown.
A reboot resets suppression; failed delivery does not consume it. Old swap-only warnings do not
suppress the first qualifying pressure warning after this update.

[`cgroup_swap.plugin`](./scripts/performance-monitoring/cgroup_swap.plugin) continues recording
cgroup v2 swap-in/out rates in `hostswap.cgroup_io` and coverage in `hostswap.coverage` inside
Netdata as its normal user. Its 256-cgroup bound and DBengine budgets remain unchanged. These
metrics are available for historical context; desktop warnings use the saved per-PID evidence.

Install the collector from the home repository after saving any files being replaced. It uses
system Python and the already installed `iotop` package; these commands install no dependencies.
The installed source and unit must remain root-owned, outside the user-writable home:

```bash
#!/usr/bin/env bash
set -euo pipefail
sudo install -d -o root -g root -m 0755 /usr/local/lib/performance-monitoring
sudo install -o root -g root -m 0644 ~/scripts/process_swap_history.py /usr/local/lib/performance-monitoring/
sudo install -o root -g root -m 0644 ~/scripts/systemd/system/process-swap-monitor.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now process-swap-monitor.service
sudo systemctl restart process-swap-monitor.service
sudo systemctl status process-swap-monitor.service --no-pager
```

The collector has only the capabilities needed for TASKSTATS and process metadata. IP sockets
are disabled; filesystem writes are restricted to its state directory and private temporary space.
Isolated system Python excludes user import paths. The user notifier retains its existing
privileges and reads sanitized historical fields. To query a past
window or a PID after that process has exited, use the saved window's end time in Unix seconds,
aligned to ten seconds (omit `--before` for the latest complete window):

```bash
#!/usr/bin/env bash
set -euo pipefail
/usr/bin/python3 ~/scripts/process_swap_history.py query --before 1792699900 --pid 123
```

Install or update the plugin and Netdata configuration after saving the files being replaced:

```bash
#!/usr/bin/env bash
set -euo pipefail
sudo install -d -m 0755 /etc/netdata/custom-plugins.d
sudo install -m 0755 ~/scripts/performance-monitoring/cgroup_swap.plugin /etc/netdata/custom-plugins.d/
sudo install -m 0644 ~/scripts/performance-monitoring/netdata.conf /etc/netdata/netdata.conf
sudo systemctl restart netdata.service
```

Allow about two minutes for complete history after startup. Netdata/API failure, missing host
samples or notification failure produce an error instead of a healthy result. Capacity checks
remain possible when the API is unavailable. The desktop notifier never needs TASKSTATS
privileges; only the dedicated collector runs as root.

Install or update the timer in a terminal from the graphical user session:

```bash
#!/usr/bin/env bash
set -euo pipefail
install -d ~/.config/systemd/user
install -m 0644 ~/scripts/install/systemd/user/netdata-memory-check.service ~/.config/systemd/user/
install -m 0644 ~/scripts/install/systemd/user/netdata-memory-check.timer ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now netdata-memory-check.timer
systemctl --user start netdata-memory-check.service
systemctl --user status netdata-memory-check.timer --no-pager
journalctl --user -u netdata-memory-check.service -n 10 --no-pager
```

The check uses system Python and the existing `notify-send`. Private suppression state lives under
`~/.local/state/netdata-memory-check/`. To test desktop delivery once without
changing normal suppression state:

```bash
#!/usr/bin/env bash
set -euo pipefail
NETDATA_CHECK_TEMP="$(mktemp -d)"
trap 'rm -rf -- "${NETDATA_CHECK_TEMP}"' EXIT
python3 ~/scripts/netdata_memory_check.py --state "${NETDATA_CHECK_TEMP}/state.json" --demand-threshold 0.001
```

A successful command means the desktop notification service accepted the request. If the user
manager bus is unavailable, run these commands from the logged-in graphical session. Remove the
timer with `systemctl --user disable --now netdata-memory-check.timer`, remove only its two files
from `~/.config/systemd/user/`, then run `systemctl --user daemon-reload`. This leaves Netdata and
its historical metrics intact. To stop only per-PID collection, run
`sudo systemctl disable --now process-swap-monitor.service`. To uninstall that collector, then
remove only `/etc/systemd/system/process-swap-monitor.service` and
`/usr/local/lib/performance-monitoring/process_swap_history.py`, and run
`sudo systemctl daemon-reload`. Keep `/var/lib/process-swap-monitor/` for historical queries;
stopping/uninstalling does not require deleting it. New pressure warnings can lack PID attribution
while collection is disabled. To stop only the extra cgroup history collection, set `cgroup_swap = no`
in `/etc/netdata/netdata.conf`, restart Netdata, then remove only
`/etc/netdata/custom-plugins.d/cgroup_swap.plugin`. Apply the same setting in the source configuration
if the change should survive reinstallation. Existing metric history expires under normal retention.

Inspect collection and history with the dashboard at `http://127.0.0.1:19999`, or:

```bash
#!/usr/bin/env bash
set -euo pipefail
curl --fail --silent --show-error 'http://127.0.0.1:19999/api/v1/data?chart=hostswap.coverage&after=-180&points=18'
curl --fail --silent --show-error 'http://127.0.0.1:19999/api/v2/data?contexts=hostswap.cgroup_io&after=-180&points=18&group_by=label,dimension&group_by_label=cgroup_path'
journalctl -u netdata.service -n 20 --no-pager
```

Coverage distinguishes tracked and measured groups, read errors and truncated discovery. Newly
created or reset groups need a second counter sample; incomplete two-minute group history is
reported as partial attribution. Host detection requires complete, current host swap history.

#### Install or update the collectors

These commands target Linux Mint based on Ubuntu noble, on amd64. System-wide configuration belongs
under `/etc`, separate from the `scripts/install/` tree used for user services.

Install the base tools and the compiler required by netatop-bpf:

```bash
#!/usr/bin/env bash
set -euo pipefail
sudo apt-get update
sudo apt-get install --no-install-recommends atop sysstat git make gcc clang-18 llvm-18 libelf-dev zlib1g-dev
```

Use the official stable Netdata repository: the Ubuntu package cannot read some network procfs
files on the HWE kernel. Download its signing key and verify the fingerprint before installing it:

```bash
#!/usr/bin/env bash
set -euo pipefail
MONITOR_SETUP_DIR="$(mktemp -d)"
curl -fL https://repository.netdata.cloud/netdatabot.gpg.key -o "${MONITOR_SETUP_DIR}/key.asc"
MONITOR_KEY_FINGERPRINT="$(gpg --show-keys --with-colons "${MONITOR_SETUP_DIR}/key.asc" | awk -F: '$1 == "fpr" { print $10; exit }')"
test "${MONITOR_KEY_FINGERPRINT}" = 6E155DC153906B73765A74A99DD4A74CECFA8F4F
gpg --batch --dearmor -o "${MONITOR_SETUP_DIR}/key.gpg" "${MONITOR_SETUP_DIR}/key.asc"
sudo install -m 0644 "${MONITOR_SETUP_DIR}/key.gpg" /usr/share/keyrings/netdata-archive-keyring.gpg
sudo install -m 0644 ~/scripts/performance-monitoring/netdata.sources /etc/apt/sources.list.d/netdata.sources
sudo apt-get update
sudo apt-get install --no-install-recommends -o Dpkg::Options::=--force-confold netdata netdata-plugin-apps
```

For future Netdata updates, retain the local configuration and repeat the configuration step below.
The repository and key setup need to be performed only once. See the
[official package installation guide](https://learn.netdata.cloud/docs/netdata-agent/installation/linux/native-linux-distribution-packages).

Build the pinned netatop-bpf revision as your normal user. The local patch adapts socket accounting
to this kernel, excludes failed receives and `MSG_PEEK`, allocates BPF counters on demand, and
restricts the collector socket to root. Keep the revision and patch together when updating them.

```bash
#!/usr/bin/env bash
set -euo pipefail
MONITOR_BUILD_DIR="$(mktemp -d)"
MONITOR_NETATOP_REVISION="$(cat ~/scripts/performance-monitoring/netatop-bpf.revision)"
git clone --no-checkout https://github.com/bytedance/netatop-bpf.git "${MONITOR_BUILD_DIR}/netatop-bpf"
cd "${MONITOR_BUILD_DIR}/netatop-bpf"
git checkout --detach "${MONITOR_NETATOP_REVISION}"
git submodule update --init --recursive
git apply --check ~/scripts/performance-monitoring/netatop-bpf.patch
git apply ~/scripts/performance-monitoring/netatop-bpf.patch
make -j2 CLANG=clang-18 LLVM_STRIP=llvm-strip-18
sudo install -m 0755 netatop /usr/local/sbin/netatop-bpf
```

#### Apply the monitoring configuration

Before changing an existing installation, save the files you intend to replace. The initial setup's
vendor defaults are preserved under `/var/backups/performance-monitoring/vendor-config/`, with a
Netdata data/configuration snapshot in `/var/backups/performance-monitoring/netdata-before-upgrade.tar.gz`.
Keep subsequent backups separate so the original recovery point is not overwritten.

The authoritative configuration is under [`scripts/performance-monitoring/`](./scripts/performance-monitoring/)
and [`scripts/systemd/system/`](./scripts/systemd/system/). Apply changes with:

```bash
#!/usr/bin/env bash
set -euo pipefail
cd ~
sudo install -m 0644 scripts/performance-monitoring/atop.default /etc/default/atop
sudo install -m 0644 scripts/performance-monitoring/sysstat.default /etc/default/sysstat
sudo install -m 0644 scripts/performance-monitoring/sysstat.conf /etc/sysstat/sysstat
sudo install -m 0644 scripts/performance-monitoring/99-performance-monitoring.conf /etc/sysctl.d/99-performance-monitoring.conf
sudo install -m 0644 scripts/performance-monitoring/netdata.conf /etc/netdata/netdata.conf
sudo install -d -m 0755 /etc/netdata/custom-plugins.d
sudo install -m 0755 scripts/performance-monitoring/cgroup_swap.plugin /etc/netdata/custom-plugins.d/
sudo install -m 0644 scripts/performance-monitoring/netdata-apps_groups.conf /etc/netdata/apps_groups.conf
sudo touch /etc/netdata/.opt-out-from-anonymous-statistics
sudo install -d -o netdata -g netdata -m 0750 /var/lib/netdata/cloud.d
sudo install -o netdata -g netdata -m 0640 scripts/performance-monitoring/netdata-cloud.conf /var/lib/netdata/cloud.d/cloud.conf
sudo install -m 0755 scripts/performance-monitoring/retain_atop_logs.py /usr/local/sbin/retain-atop-logs
for UNIT in netatop-bpf.service performance-log-retention.service performance-log-retention.timer; do
    sudo install -m 0644 "scripts/systemd/system/${UNIT}" "/etc/systemd/system/${UNIT}"
done
for UNIT in atop.service atop-rotate.timer sysstat-collect.timer sysstat-summary.timer netdata.service; do
    sudo install -D -m 0644 "scripts/systemd/system/${UNIT}.d/10-performance-monitoring.conf" "/etc/systemd/system/${UNIT}.d/10-performance-monitoring.conf"
done
printf 'sysstat sysstat/enable boolean true\n' | sudo debconf-set-selections
sudo sysctl -p /etc/sysctl.d/99-performance-monitoring.conf
sudo systemctl daemon-reload
sudo systemctl enable --now netatop-bpf.service atopacct.service atop.service atop-rotate.timer sysstat.service sysstat-collect.timer sysstat-summary.timer netdata.service performance-log-retention.timer
sudo systemctl restart netatop-bpf.service atop.service netdata.service
sudo systemctl restart atop-rotate.timer sysstat-collect.timer sysstat-summary.timer performance-log-retention.timer
sudo chmod 0750 /var/log/atop /var/log/sysstat
sudo find /var/log/atop -maxdepth 1 -type f -name 'atop_*' -exec chmod 0640 {} +
```

Atop rotates daily at midnight. Sysstat summarizes, compresses and expires old files after midnight.
Their age-based expiry is approximate because cleanup uses whole elapsed days and runs daily.
Persistent daily timers catch up after the computer was off or suspended. The distribution's cron
wrappers defer to systemd, so no additional cron collector is needed.

#### Investigate a slow period

Use the computer's local timezone. For example, replace the date and times below with the incident:

```bash
#!/usr/bin/env bash
set -euo pipefail
sudo atop -r /var/log/atop/atop_20260909 -b 140000 -e 143000
```

Within atop, `t` advances and `T` goes back one sample. Use `m` for memory, `d` for disk, `n` for
network, `s` for scheduling/wait, `c` for command arguments and `j` for containers. Uppercase `M`,
`D`, `N` and `C` sort by memory, disk, network and CPU respectively. `q` exits.

For system-level details, set the incident's sysstat filename and query the same interval:

```bash
#!/usr/bin/env bash
set -euo pipefail
MONITOR_DAY=/var/log/sysstat/sa20260909
sudo sar -u ALL -r ALL -S -W -B -q ALL -f "${MONITOR_DAY}" -s 14:00:00 -e 14:30:00
sudo sar -d -p -f "${MONITOR_DAY}" -s 14:00:00 -e 14:30:00
sudo sar -n DEV,EDEV,TCP,ETCP -f "${MONITOR_DAY}" -s 14:00:00 -e 14:30:00
```

For an older `.xz` archive, use `sudo xz -dc /var/log/sysstat/saYYYYMMDD.xz > /tmp/incident.sa`
and pass `/tmp/incident.sa` to `sar -f`. Choose an unused temporary filename and remove it afterwards.
Correlate events with `sudo journalctl -k --since 'YYYY-MM-DD HH:MM:SS' --until 'YYYY-MM-DD HH:MM:SS'`.

Look for memory/IO **PSI** pressure together with swap-in/swap-out, then inspect processes at that
time. Swap occupancy alone is insufficient: this computer also uses compressed zram. For disk
latency, inspect queueing and request latency alongside `iowait`. In Netdata, select the same period
and compare system pressure, applications, disk and network/container charts. Network counters are
TCP/UDP bytes attributed to socket operations, not a packet capture or a record of remote content.

#### Automatic incident capture

The service watches I/O and memory PSI once a second. Sustained pressure starts an episode with
`biosnoop` request/queue latency, `biolatency` disk histograms, recent host samples and before/after
process snapshots. Those snapshots include CPU, RSS/swap, I/O byte counters, cgroup membership and
per-thread delay counters. No environment variables, full command lines or application payloads are
collected by this incident recorder. Existing atop recordings have their own command-line policy.

Thresholds, sustained duration, capture duration, cooldown, retention and minimum free space live in
[`incident-capture.json`](./scripts/performance-monitoring/incident-capture.json). A cooldown limits
automatic attempts, including failures; manual requests bypass it. Only one capture runs at a time,
and additional manual requests received during a capture are discarded. A persistent slowdown can
produce another episode after cooldown. The service bounds collector output and total episode size;
its [system unit](./scripts/systemd/system/performance-incident.service) bounds CPU and memory use.
Systemd reports successful startup only after the manual-capture signal handlers are ready.

Install the tools and the headers matching the running kernel, then install or update this component
without restarting the other collectors. Preserve any existing files at the destinations first.
The initial installation's backup is under `/var/backups/performance-monitoring/incidents-*/`.

```bash
#!/usr/bin/env bash
set -euo pipefail
cd ~
sudo apt-get install --no-install-recommends bpfcc-tools "linux-headers-$(uname -r)"
sudo install -d -m 0755 /usr/local/lib/performance-monitoring /etc/performance-monitoring
sudo install -m 0644 scripts/performance-monitoring/incident_capture.py scripts/performance-monitoring/bcc_ready.py /usr/local/lib/performance-monitoring/
sudo install -m 0644 scripts/performance-monitoring/incident-capture.json /etc/performance-monitoring/incident-capture.json
sudo install -m 0644 scripts/systemd/system/performance-incident.service /etc/systemd/system/performance-incident.service
sudo install -m 0644 scripts/performance-monitoring/99-performance-delayacct.cfg /etc/default/grub.d/99-performance-delayacct.cfg
sudo python3 /usr/local/lib/performance-monitoring/incident_capture.py check-config
sudo update-grub
sudo grub-script-check /boot/grub/grub.cfg
sudo systemctl daemon-reload
sudo systemctl enable performance-incident.service
sudo systemctl restart performance-incident.service
```

Request a capture while a slowdown is occurring, then inspect its completion in the journal:

```bash
#!/usr/bin/env bash
set -euo pipefail
sudo systemctl kill --kill-who=main --signal=USR1 performance-incident.service
sudo journalctl -u performance-incident.service --since '5 minutes ago' --no-pager
sudo find /var/log/performance-incidents -mindepth 1 -maxdepth 1 -type d -name 'incident-*'
```

The journal prints the episode directory and terminal status. Set `INCIDENT_DIR` to that exact path:

```bash
#!/usr/bin/env bash
set -euo pipefail
INCIDENT_DIR=/var/log/performance-incidents/incident-YYYYMMDDTHHMMSSZ-ID
sudo cat "${INCIDENT_DIR}/report.txt"
sudo python3 -m json.tool "${INCIDENT_DIR}/manifest.json"
sudo less "${INCIDENT_DIR}/biosnoop.stdout.log"
sudo less "${INCIDENT_DIR}/biolatency.stdout.log"
```

`summary.json` contains process I/O/delay rankings, cgroups and counter-quality flags; raw process
snapshots remain in the same directory. Cgroups retain container IDs for correlation with atop and
Netdata. Snapshot comparisons cover surviving identities; short-lived or exited processes require
atop's accounting history. New/unmatched and exited threads are reported as incomplete coverage.
Do not interpret a zero delay counter as evidence of no waiting, especially before boot enablement.

Directory names, host samples, manifests and histogram clocks use UTC; atop/sar examples above use
local time. Biosnoop's `TIME(s)` is relative to its first observed event. The first event's receipt
time in `biosnoop.stderr.log` supplies an approximate UTC anchor, subject to event-buffer delay.
`QUE(ms)` measures queueing (`-1` means unavailable), `LAT(ms)` measures request latency, and the disk
histograms include queueing. A high-volume issuer or blocked task is a diagnostic candidate; it does
not by itself prove causation. Buffered writeback and this host's encrypted storage can attribute block requests
to kernel workers, so correlate the trace with process byte deltas and memory/PSI history.

Read `manifest.json` before trusting completeness. `partial` means a timeout, early collector exit,
lost events/map updates, an output limit, cancellation or an incomplete snapshot; `failed` records an
orchestration error. A recorder killed before finalization is marked `interrupted` on recovery. Collector stderr
is retained for diagnosis, including harmless compiler warnings. The wrapper gates kernel collection
until all hooks and buffers are ready, checks that startup maps are empty, and records map-update
failures separately from perf-buffer loss. Biosnoop's final statistics include unknown issuer counts.
The tool's printed column header alone is not a readiness signal. If a kernel
or BCC update breaks attachment, inspect stderr and matching kernel headers, then retry manually.
The wrapper adapts the packaged block-event structure to verified kernel field offsets and refuses
unknown layouts. Revalidate a manual capture after changing its compatibility code or the service's
execution restrictions, since successful attachment alone does not prove system-wide visibility.

Retention removes complete episode directories, oldest first, on age, size or low free-space limits.
Active captures and episodes observed open by readers are preserved. Before a longer investigation,
pin an episode with `sudo touch "${INCIDENT_DIR}/KEEP"`; remove that marker to resume expiry. Copy the
whole directory outside the rotating log root to archive it. Protected data can exceed the budget;
new captures are skipped when there is insufficient room. Cleanup runs hourly and around captures.
Reports and cooldown state are root-only and stay outside Git.

To remove only incident capture, retain its reports and undo next-boot delay enablement:

```bash
#!/usr/bin/env bash
set -euo pipefail
sudo systemctl disable --now performance-incident.service
sudo rm /etc/systemd/system/performance-incident.service
sudo rm /etc/default/grub.d/99-performance-delayacct.cfg
sudo rm /etc/performance-monitoring/incident-capture.json
sudo rm /usr/local/lib/performance-monitoring/incident_capture.py /usr/local/lib/performance-monitoring/bcc_ready.py
sudo systemctl daemon-reload
sudo update-grub
```

Restore any pre-existing local overrides from your backup. The runtime sysctl and other collectors
remain installed. Remove `bpfcc-tools` separately if no other workflow uses it; inspect the package
manager's proposed removal list. Delete `/var/log/performance-incidents/` and
`/var/lib/performance-incident/` separately only when their retained data is no longer needed.

#### Check health, storage and recovery

```bash
#!/usr/bin/env bash
set -euo pipefail
systemctl status atop atopacct netatop-bpf netdata performance-incident --no-pager
systemctl list-timers atop-rotate.timer sysstat-collect.timer sysstat-summary.timer performance-log-retention.timer
sysctl kernel.task_delayacct
sudo ss -ltnp '( sport = :19999 )'
sudo du -sh /var/log/atop /var/log/sysstat /var/cache/netdata /var/log/performance-incidents
df -h /var
sudo journalctl -u atop -u atopacct -u netatop-bpf -u netdata -u performance-log-retention --since today --no-pager
sudo journalctl --namespace=netdata -u netdata.service --since today --no-pager
sudo journalctl -u performance-incident.service --since today --no-pager
```

Netdata's collector logs use the `netdata` journal namespace; its service lifecycle also appears
in the default journal.

Recheck disk growth after a few days. Adjust atop's interval/maximum age in
[`atop.default`](./scripts/performance-monitoring/atop.default), the disk budget in
[`retain_atop_logs.py`](./scripts/performance-monitoring/retain_atop_logs.py), and dashboard storage
in [`netdata.conf`](./scripts/performance-monitoring/netdata.conf); then reapply the configuration.
The retention service reports removed files and warns when protected files exceed the budget.

If recording stops, inspect its journal and available disk space, then restart only the affected
service. If network columns are empty, check `netatop-bpf.service` and rerun its small loopback check,
especially after a kernel or collector update:

```bash
#!/usr/bin/env bash
set -euo pipefail
sudo python3 ~/scripts/performance-monitoring/verify_netatop_bpf.py
```

After changing the BPF binary, restart `netatop-bpf` followed by `atop`. Restarting a collector creates
a boundary in the history; its first sample can contain totals since boot, so exclude it when
estimating an interval's consumption. Netdata's cloud state can be checked with
`sudo netdatacli aclk-state`; this local setup should report `Claimed: No` and `Online: No`.

#### Check the NVMe SSD health

This host's system disk is a DRAM-less NVMe SSD: it keeps its flash mapping table in a small host
memory buffer, so sustained random 4 KiB writes, such as heavy swap traffic, are its weakest
workload and can raise device latency by orders of magnitude while the kernel reports no error.
`nvme-cli` and `smartmontools` give the health, error-log and firmware views:

```bash
#!/usr/bin/env bash
set -euo pipefail
sudo apt-get install --no-install-recommends nvme-cli smartmontools
```

Installing `smartmontools` enables `smartmontools.service` (alias `smartd.service`), which polls
SMART periodically and logs to the journal under the `smartmontools` unit name.
The [desktop storage alert service](#desktop-disk-space-notifications) forwards critical `smartd`
journal entries for NVMe devices to the desktop. It reads Netdata and SMART independently
and keeps a journal cursor in private runtime state so it can retry a failed send and avoid
repeating an accepted notification. Check delivery in the `netdata-disk-alert.service` user journal.

Inspect the device with:

```bash
#!/usr/bin/env bash
set -euo pipefail
sudo nvme smart-log /dev/nvme0
sudo nvme error-log /dev/nvme0 -e 8
sudo nvme fw-log /dev/nvme0
sudo smartctl -x /dev/nvme0
sudo journalctl -u smartmontools --since today --no-pager
```

A healthy device shows `critical_warning` 0, `media_errors` 0, no error-log entries and zero
thermal transitions. When a slowdown coincides with high `await` and a full queue on `nvme0n1` in
`sar -d -p` while those counters stay clean, suspect the write workload rather than the device:
compare the `cryptdata` and `vgmint-swap` rows above it, which add only the encryption cost, and
the swap-out rate from `sar -W`. Kernel-side faults, if any, appear in
`sudo journalctl -k | grep -i nvme`. The current firmware is shown by
`nvme id-ctrl /dev/nvme0 | grep '^fr '`; the vendor publishes updates only through its Windows
tool. To remove the tools, run `sudo systemctl disable --now smartmontools` followed by
`sudo apt-get remove nvme-cli smartmontools`.

#### Remove the monitoring setup

First remove the [incident capture component](#automatic-incident-capture) using its removal commands
above, if installed. Also remove the [desktop timer and per-PID collector](#host-swap-and-thrashing-notifications)
using their removal instructions above. Then stop the remaining collectors. These commands retain
historical data:

```bash
#!/usr/bin/env bash
set -euo pipefail
sudo systemctl disable --now performance-log-retention.timer atop-rotate.timer sysstat-collect.timer sysstat-summary.timer atop.service atopacct.service netatop-bpf.service sysstat.service netdata.service
sudo rm /etc/systemd/system/netatop-bpf.service /etc/systemd/system/performance-log-retention.service /etc/systemd/system/performance-log-retention.timer
for UNIT in atop.service atop-rotate.timer sysstat-collect.timer sysstat-summary.timer netdata.service; do
    sudo rm "/etc/systemd/system/${UNIT}.d/10-performance-monitoring.conf"
done
sudo rm /usr/local/sbin/netatop-bpf /usr/local/sbin/retain-atop-logs
sudo rm /etc/sysctl.d/99-performance-monitoring.conf
sudo sysctl -w kernel.task_delayacct=0
sudo cp -a /var/backups/performance-monitoring/vendor-config/. /
sudo rm /etc/netdata/apps_groups.conf
printf 'sysstat sysstat/enable boolean false\n' | sudo debconf-set-selections
sudo systemctl daemon-reload
```

If uninstalling on another machine, restore its own backups instead of the initial setup's backup.
Keep Netdata's cloud and telemetry opt-outs when retaining the package. To remove the packages too,
use `sudo apt-get remove atop sysstat netdata 'netdata-plugin-*' netdata-dashboard netdata-user`, then
remove `/etc/apt/sources.list.d/netdata.sources` and `/usr/share/keyrings/netdata-archive-keyring.gpg`.
Review the proposed package removal list. Historical files under `/var/log/atop`, `/var/log/sysstat`
and `/var/cache/netdata` can be removed separately once they are no longer needed.

### Fix system crash

#### Core dump capture and filtering

[`scripts/core-dump-filter/core_dump_filter.py`](scripts/core-dump-filter/core_dump_filter.py) is an
optional kernel pipe collector.
It ignores the exact kernel `%e` process names in
[`ignore.conf`](scripts/core-dump-filter/ignore.conf) before reading the dump. Other captures go to
`/root/coredumps/` as `root:root`, mode `0600`; use sudo to inspect or move them. The source files in
this repository do not activate the collector. It needs Linux 5.3 or newer (pipe arguments preserve
spaces in names) and the existing system Python, without Poetry or third-party packages at runtime.

The original native setup, before enabling the filter, is:

| Setting | Original configuration |
| --- | --- |
| `/etc/sysctl.d/99-local-coredumps.conf` | `kernel.core_pattern=/root/coredumps/core-%e-%s-%u-%g-%p-%t` |
| `/etc/tmpfiles.d/local-coredumps.conf` | `d /root/coredumps 1733 root root - -` |
| `/etc/security/limits.d/90-coredumps.conf` | `* - core unlimited` and `root - core unlimited` |
| `/root` | `root:root`, mode `0711` |
| `/root/coredumps` | `root:root`, mode `1733`, sticky and writable but not listable by other users |
| Native core files | Mode `0600`; ownership follows the kernel's native dump rules |
| Other active sysctls | `kernel.core_pipe_limit=16`, `fs.suid_dumpable=2` |

The last two sysctls originally came from the installed systemd-coredump package's
`/usr/lib/sysctl.d/50-coredump.conf`; the local `99-local-coredumps.conf` overrides its collector.
The supplied [native](scripts/core-dump-filter/native.sysctl.conf) and
[filtered](scripts/core-dump-filter/filter.sysctl.conf) templates set these values explicitly so a
new machine does not depend on that package. Mode `2` also permits privileged-process dumps, which
the filter always keeps accessible only to root. PAM limits apply to new login sessions; a systemd
service has its own limits. Check a real process with `prlimit --pid PID --core`; configure that
service's `LimitCORE=` separately if needed.

**Save the destination machine's previous configuration before the first installation.** Run the
following in a terminal as the desktop user. Keep the printed backup path for rollback; this backup
contains settings, not the existing core files. Do not replace an earlier installation's backup
when updating the collector.

```bash
#!/usr/bin/env bash
set -euo pipefail
COREDUMP_BACKUP="$(sudo mktemp -d /root/core-dump-backup.XXXXXXXX)"
for COREDUMP_FILE in /etc/sysctl.d/99-local-coredumps.conf /etc/tmpfiles.d/local-coredumps.conf /etc/security/limits.d/90-coredumps.conf; do
    if sudo test -e "${COREDUMP_FILE}" || sudo test -L "${COREDUMP_FILE}"; then
        sudo cp -a --parents -- "${COREDUMP_FILE}" "${COREDUMP_BACKUP}/"
    else
        sudo mkdir -p -- "${COREDUMP_BACKUP}$(dirname -- "${COREDUMP_FILE}")"
        sudo touch -- "${COREDUMP_BACKUP}${COREDUMP_FILE}.absent"
    fi
done
/usr/sbin/sysctl kernel.core_pattern kernel.core_pipe_limit fs.suid_dumpable | sudo tee "${COREDUMP_BACKUP}/runtime.sysctl.conf"
sudo stat -c '%a %u %g %n' /root | sudo tee "${COREDUMP_BACKUP}/modes.txt"
if sudo test -d /root/coredumps; then
    sudo stat -c '%a %u %g %n' /root/coredumps | sudo tee -a "${COREDUMP_BACKUP}/modes.txt"
fi
printf 'Keep this backup path: %s\n' "${COREDUMP_BACKUP}"
```

**Install and activate the filter.** On a fresh machine, leave `/root` private (`0700`); this
root-run collector does not require opening traversal. Existing permissions can remain as they are.
Install only the reviewed copy into the root-owned location, not a link into the home checkout.
All components of its installation path must belong to root and not be writable by other users.
This first-install recipe refuses existing collector directories, including an inactive or
customized installation. Use the update procedure below for an existing installation.

First inspect the installation parents:

```bash
#!/usr/bin/env bash
set -euo pipefail
namei -l /usr/local/lib /etc
```

Stop before installing if an ancestor is not root-owned, is writable by group/others, or a symlink
leads into a user-controlled tree. Resolve that condition first. The collector's `--check` validates
the configuration and dump-directory trees; it does not validate its own installation ancestry.

```bash
#!/usr/bin/env bash
set -euo pipefail
for COREDUMP_DESTINATION in /usr/local/lib/core-dump-filter /etc/core-dump-filter; do
    if sudo test -e "${COREDUMP_DESTINATION}" || sudo test -L "${COREDUMP_DESTINATION}"; then
        printf 'Existing destination: %s; use the update procedure.\n' "${COREDUMP_DESTINATION}" >&2
        exit 1
    fi
done
sudo install -d -o root -g root -m 0755 /usr/local/lib/core-dump-filter /etc/core-dump-filter
sudo install -o root -g root -m 0644 ~/scripts/core-dump-filter/core_dump_filter.py /usr/local/lib/core-dump-filter/core_dump_filter.py
sudo install -o root -g root -m 0644 ~/scripts/core-dump-filter/ignore.conf /etc/core-dump-filter/ignore.conf
sudo install -o root -g root -m 0644 ~/scripts/core-dump-filter/local-coredumps.tmpfiles.conf /etc/tmpfiles.d/local-coredumps.conf
sudo install -o root -g root -m 0644 ~/scripts/core-dump-filter/90-coredumps.limits.conf /etc/security/limits.d/90-coredumps.conf
sudo systemd-tmpfiles --create /etc/tmpfiles.d/local-coredumps.conf
sudo /usr/bin/python3 -I /usr/local/lib/core-dump-filter/core_dump_filter.py --check
sudo install -o root -g root -m 0644 ~/scripts/core-dump-filter/filter.sysctl.conf /etc/sysctl.d/99-local-coredumps.conf
sudo /usr/sbin/sysctl -p /etc/sysctl.d/99-local-coredumps.conf
/usr/sbin/sysctl kernel.core_pattern kernel.core_pipe_limit fs.suid_dumpable
```

The pattern must now start with `|/usr/bin/python3 -I /usr/local/lib/core-dump-filter/`.
This takes effect immediately for subsequent crashes and survives reboot; PAM-limit changes need a
new login. It does not restart applications or remove existing dumps. Other sysctl files or another
crash collector can override the pattern later, so check it again after reboot or package changes.
Install the [desktop alerts](#core-dump-alerts) separately if they are not already configured.

**Change exclusions or update the code.** Edit `/etc/core-dump-filter/ignore.conf` with `sudoedit`,
then run the installed collector's `--check`. The next crash reads the new list; no service restart
is needed. For a portable change, also update the repository's `ignore.conf` and install that copy.
Entries are literal kernel `%e` names, at most 15 bytes, one per line; blank lines and `#` comments
are accepted, and surrounding whitespace is removed. There are no wildcards or executable paths.
Read `/proc/PID/comm` to identify a process. For unusual names, account for the kernel's `%e`
normalization: `/` becomes `!`, and empty names, `.` and `..` are adjusted. The initial panel names
need no conversion. The panel plugin instance number is part of its name;
if it changes, update the entry. Other plugins using the same wrapper remain eligible for capture.
To update the code, save the installed copy, repeat only its `install` command above, and run
`--check`; do not overwrite a customized ignore list with the defaults.

**Check capture and diagnose failures.** These commands inspect configuration and pending files
without deliberately crashing a desktop application:

```bash
#!/usr/bin/env bash
set -euo pipefail
sudo /usr/bin/python3 -I /usr/local/lib/core-dump-filter/core_dump_filter.py --check
/usr/sbin/sysctl kernel.core_pattern kernel.core_pipe_limit fs.suid_dumpable
sudo stat -c '%a %U:%G %n' /root /root/coredumps
sudo ls -lah /root/coredumps/
sudo journalctl -t core-dump-filter -n 30 --no-pager
```

Complete captures retain the `core-NAME-SIGNAL-UID-GID-PID-TIME` layout. PID is the global host PID
(`%P`); unsafe name bytes are percent-encoded, and collisions receive a random suffix instead of
overwriting an existing file. All-zero chunks are stored as sparse holes. A zero original core
limit skips capture; a finite limit caps the logical bytes written. A proven truncated capture has
the `.partial` suffix. This logical-byte cap is not identical to native sparse-hole accounting.
Read, write or sync failures retain the available prefix as `.partial` when possible; publication
failure or abrupt termination can leave a hidden `.core-dump-filter-*` file. These hidden files
need manual inspection and are not included in desktop alerts. Logging is best effort through
syslog/journald. An unavailable or invalid ignore list logs an error and captures without exclusions;
`--check` instead fails so it can be corrected before activation.

The collector runs in the host's initial namespaces and stores eligible dumps in the host directory,
including crashes from containers or services with a private `/root`. This differs from ordinary
native file capture, whose path is resolved in the crashing process's filesystem namespace;
privileged native dumps using the `suidsafe` mode can instead use the initial root. It does not change
the limits of applications launched by the panel. The kernel invokes the collector before the
exclusion decision; ignoring avoids reading and storing that stream. At most 16 collectors run
concurrently; excess captures are skipped by the kernel. There is no retention or storage cap.

**Restore the previous capture configuration.** Substitute the backup path from this machine's
first installation. Restore its saved files or remove only files marked originally absent, then
restore and inspect the saved runtime sysctls. Do not copy another machine's rollback settings.

```bash
#!/usr/bin/env bash
set -euo pipefail
COREDUMP_BACKUP=/root/core-dump-backup.REPLACE_WITH_SAVED_NAME
for COREDUMP_FILE in /etc/sysctl.d/99-local-coredumps.conf /etc/tmpfiles.d/local-coredumps.conf /etc/security/limits.d/90-coredumps.conf; do
    if sudo test -f "${COREDUMP_BACKUP}${COREDUMP_FILE}.absent"; then
        sudo rm -f -- "${COREDUMP_FILE}"
    else
        sudo cp -a -- "${COREDUMP_BACKUP}${COREDUMP_FILE}" "${COREDUMP_FILE}"
    fi
done
sudo /usr/sbin/sysctl -p "${COREDUMP_BACKUP}/runtime.sysctl.conf"
/usr/sbin/sysctl kernel.core_pattern kernel.core_pipe_limit fs.suid_dumpable
if [[ "$(/usr/sbin/sysctl -n kernel.core_pattern)" == *core_dump_filter.py* ]]; then
    printf 'The filter is still configured; keep its installed files.\n' >&2
    exit 1
fi
sudo rm -- /usr/local/lib/core-dump-filter/core_dump_filter.py /etc/core-dump-filter/ignore.conf
sudo rmdir -- /usr/local/lib/core-dump-filter /etc/core-dump-filter
sudo cat "${COREDUMP_BACKUP}/modes.txt"
```

Use the recorded modes/owners to restore `/root/coredumps` if it existed before installation.
The installation does not change `/root` itself. Keep dumps and the backup until reviewed; remove
neither directory as part of uninstalling the filter. Desktop alerts continue watching existing
files independently of which collector creates them.

**Reproduce the original native setup instead of using the filter.** Install
`native.sysctl.conf` as `/etc/sysctl.d/99-local-coredumps.conf`, and install the same tmpfiles and PAM
templates shown above. Create the directory with `systemd-tmpfiles --create` and apply that sysctl
file with `/usr/sbin/sysctl -p`. Native capture additionally needs traversal through `/root`.
Before opening it, save and review the modes/owners of its direct children; handle symlinks and
non-root-owned entries separately. Make other child directories private and remove group/other
access from regular files, preserving root's access. Only after that privacy preparation, set
`/root` to `root:root` mode `0711`. Keep future children private too. The collector's filtered mode
does not require this change. The [kernel interface reference](https://man7.org/linux/man-pages/man5/core.5.html) describes
native filenames, pipe collectors and namespace behavior.

#### Core dump alerts

The [core dump monitor](scripts/core_dump_alert.py) reports new native core files and reminds the
desktop user every hour while files remain in `/root/coredumps/`. Moving the last core elsewhere
stops future reminders. The monitor reads file metadata only and never moves or deletes dumps.
The hourly interval includes time spent suspended; a fresh check after resume handles overdue alerts.

Configure [capture with or without filtering](#core-dump-capture-and-filtering) first. The monitor
considers regular files named `core-*` in the host directory, including marked partial captures,
and ignores symlinks, hidden temporary files and subdirectories. Its behavior does not depend on
whether the kernel writes native files or invokes the optional filter.

The root-owned publisher can enumerate the protected directory. Its sandbox exposes only a
read-only bind of `/root/coredumps` inside an otherwise hidden home directory tree.
It publishes anonymous file identities under `/run/core-dump-alert/`; the user service uses those
identities to detect new arrivals and suppress duplicate notifications. Private reminder state is
under `~/.local/state/core-dump-alert/`. Only the root-owned installed script copy runs as root.

Install or update from a terminal in the graphical user session. Before an update, save any local
changes to the installed files being replaced. These commands use the existing system Python,
systemd and `notify-send`; no additional Python packages are needed.

```bash
#!/usr/bin/env bash
set -euo pipefail
sudo install -d -o root -g root -m 0755 /usr/local/lib/core-dump-alert
sudo install -o root -g root -m 0644 ~/scripts/core_dump_alert.py /usr/local/lib/core-dump-alert/
sudo install -o root -g root -m 0644 ~/scripts/systemd/system/core-dump-publish.service /etc/systemd/system/
sudo install -o root -g root -m 0644 ~/scripts/systemd/system/core-dump-publish.path /etc/systemd/system/
sudo install -o root -g root -m 0644 ~/scripts/systemd/system/core-dump-publish.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now core-dump-publish.path core-dump-publish.timer
sudo systemctl start core-dump-publish.service
install -d ~/.config/systemd/user
install -m 0644 ~/scripts/install/systemd/user/core-dump-alert.service ~/.config/systemd/user/
install -m 0644 ~/scripts/install/systemd/user/core-dump-alert.path ~/.config/systemd/user/
install -m 0644 ~/scripts/install/systemd/user/core-dump-alert.timer ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now core-dump-alert.path core-dump-alert.timer
systemctl --user start core-dump-alert.service
```

Path watchers normally trigger new-file checks immediately. Both sides also check periodically for
missed events, login and notification retries; these checks do not send a popup every minute.
An empty directory stays quiet. Desktop delivery failure leaves the reminder pending. Missing,
invalid or stale publisher data produces a journal error rather than a false empty-directory result.
After resume, notification waits for fresh publisher data. A successful notification command means
the desktop notification service accepted the request; desktop quiet mode can still hide the popup.

Check the installed units and recent results with:

```bash
#!/usr/bin/env bash
set -euo pipefail
sudo systemctl show core-dump-publish.path core-dump-publish.timer core-dump-publish.service -p Id -p ActiveState -p Result
systemctl --user show core-dump-alert.path core-dump-alert.timer core-dump-alert.service -p Id -p ActiveState -p Result
sudo journalctl -u core-dump-publish.service -n 20 --no-pager
journalctl --user -u core-dump-alert.service -n 20 --no-pager
sudo ls -lh /root/coredumps/
```

A path watcher stopped by its start-rate limit needs an explicit restart. Timers provide fallback
checks, but do not repair failed watchers. Recover the affected units with:

```bash
#!/usr/bin/env bash
set -euo pipefail
sudo systemctl reset-failed core-dump-publish.service core-dump-publish.path
sudo systemctl restart core-dump-publish.path core-dump-publish.timer
sudo systemctl start core-dump-publish.service
systemctl --user reset-failed core-dump-alert.service core-dump-alert.path
systemctl --user restart core-dump-alert.path core-dump-alert.timer
systemctl --user start core-dump-alert.service
```

To remove the monitor, disable its triggers before removing only its installed files:

```bash
#!/usr/bin/env bash
set -euo pipefail
systemctl --user disable --now core-dump-alert.path core-dump-alert.timer
systemctl --user stop core-dump-alert.service
rm ~/.config/systemd/user/core-dump-alert.service ~/.config/systemd/user/core-dump-alert.path ~/.config/systemd/user/core-dump-alert.timer
systemctl --user daemon-reload
sudo systemctl disable --now core-dump-publish.path core-dump-publish.timer
sudo systemctl stop core-dump-publish.service
sudo rm /etc/systemd/system/core-dump-publish.service /etc/systemd/system/core-dump-publish.path /etc/systemd/system/core-dump-publish.timer
sudo rm /usr/local/lib/core-dump-alert/core_dump_alert.py
sudo systemctl daemon-reload
```

This preserves native capture, all pending core files, and private reminder state. There is no
automatic dump retention or storage cap. Keep archived dumps outside the watched directory.

#### Core dump exclusions

The exact kernel `%e` names ignored by the collector are listed in
[ignore.conf](scripts/core-dump-filter/ignore.conf). They take effect only after the filter is
installed and activated as described above. Starting the Flow container resets
`kernel.core_pattern`; after each Flow start, restore the filter with
`sudo /usr/sbin/sysctl -p /etc/sysctl.d/99-local-coredumps.conf`.

#### Restore GNOME Keyring SSH after a crash

When desktop applications use `$XDG_RUNTIME_DIR/keyring/ssh`, the GNOME Keyring daemon must
restart with its SSH component as well as its password and PKCS#11 components. The
[user service override](scripts/install/systemd/user/gnome-keyring-daemon.service.d/ssh.conf)
includes SSH in the startup command and keeps automatic restart on failure. It leaves the
distribution's service file intact.

Install or update the override as the desktop user, without sudo:

```sh
mkdir -p ~/.config/systemd/user/gnome-keyring-daemon.service.d
cp ~/scripts/install/systemd/user/gnome-keyring-daemon.service.d/ssh.conf \
    ~/.config/systemd/user/gnome-keyring-daemon.service.d/ssh.conf
systemctl --user daemon-reload
systemctl --user enable --now gnome-keyring-daemon.socket gnome-keyring-daemon.service
```

The updated command applies at the next daemon start. If the daemon is already running without
SSH, activate that component without restarting the password service:

```sh
gnome-keyring-daemon --start --components=ssh
```

Check the loaded override and restart policy with `systemctl --user cat gnome-keyring-daemon.service`
and `systemctl --user show gnome-keyring-daemon.service -p ExecStart -p Restart`. Check service
health with `systemctl --user status gnome-keyring-daemon.service` and
`journalctl --user -u gnome-keyring-daemon.service`. Use
`SSH_AUTH_SOCK="$XDG_RUNTIME_DIR/keyring/ssh" ssh-add -l` to confirm that the SSH agent responds.
Applications already using that socket do not need to be reopened after recovery.

To remove this override, run the following commands. The distribution's startup command applies
at the next daemon start; the password service remains enabled:

```sh
rm ~/.config/systemd/user/gnome-keyring-daemon.service.d/ssh.conf
systemctl --user daemon-reload
```

#### Rebuild GNOME Keyring and GCR repairs

The maintained [source manifest](scripts/gcr-build/sources.json) pins the Ubuntu sources, archive
checksums, package versions and target architecture for the local OpenSession and GCR prompt-lifetime
repairs. The patches include their regression tests. The
[rebuild tool](scripts/gcr-build/rebuild.py) reconstructs the Docker image chain from the pinned
public Ubuntu image; it needs no previously built local image or extracted source checkout.

Run from the root of a cloned dotfiles checkout. The host needs Python 3.11 or newer,
the normal Ubuntu Debian package tools and a working native Linux amd64 Docker daemon with BuildKit.
Run as the desktop user with existing Docker access. Build dependencies are installed only inside
Docker. Compilation and native package tests run as an unprivileged user; tests have no host mounts,
desktop sockets or network access. No command below automatically restarts the session or changes PAM.

```sh
python3 scripts/gcr-build/rebuild.py build --output scripts/gcr-build/build/output
python3 scripts/gcr-build/rebuild.py verify scripts/gcr-build/build/output/packages
```

Generated files live under the Git-ignored `scripts/gcr-build/build/` directory. The output directory
must not exist. Each run retains authenticated source inputs, extracted patched
trees, build/test logs, image identities, all native packaging outputs and a selected package directory
with its checksums. Only the daemon, coupled GCR/GCK runtime group and matching debug packages listed
in the source manifest are selected; PAM and PKCS#11 packages are not selected. Source extraction also
checks the pinned `.dsc`; `dpkg-source --no-check` avoids requiring the publisher's individual signing
key after every downloaded artifact has already passed its pinned checksum. For offline source reuse,
repeat `--source-cache DIRECTORY` for existing archive directories; cached inputs receive the same
hash checks. Dependency acquisition still needs authenticated Ubuntu APT repositories.

Before installing, preserve the currently installed package group in a new rollback directory:

```sh
python3 scripts/gcr-build/rebuild.py snapshot \
    --output scripts/gcr-build/build/rollback --cache /var/cache/apt/archives
```

The snapshot requires the existing package group, including its debug symbols. It copies matching
cached `.deb`/`.ddeb` files or downloads the exact installed versions using APT, without installing
anything. Repeat `--cache DIRECTORY` to supply earlier build outputs or retained original packages.
This is necessary for locally versioned packages that Ubuntu cannot supply. If an original version
is unavailable or the installed package group differs, stop before installation and preserve the
existing environment; the snapshot must complete and verify successfully first.

`verify` checks actual Debian package identities, the exact selected set and every payload hash. It
prints an APT simulation command and an interactive installation command with explicit package paths.
Review and run the simulation first. Stop if it proposes changes outside the intended package group.
Then run the printed installation command and check `sudo apt-get check`. Installation does not
restart the live keyring; log out and back in to renew session processes and loaded libraries.
Check `systemctl --user status gnome-keyring-daemon.service` and its journal after activation.
Native package tests establish regression behavior, not attribution of every historical crash or
long-term stability on a different host. The keyring suite reports PAM tests skipped when its
disposable PAM configuration is absent; no host PAM configuration is exposed to tests.

To remove the local repair, verify the saved originals and use the printed APT commands to restore
the complete original group, reviewing the intended downgrade before confirming it:

```sh
python3 scripts/gcr-build/rebuild.py verify --rollback scripts/gcr-build/build/rollback
```

Log out and back in after restoration. Keep the rollback archives and manifests outside Git, along
with any corrected packages needed for later reinstallation. The build does not delete images or
output directories; preserve needed archives before manually removing its generated files. When
updating the repair, change the source manifest/pins and patches together and validate a new output
directory before replacing installed packages. Authenticated source pins do not freeze future
APT build-dependency versions or guarantee byte-identical package rebuilds.

#### Manual XFCE recovery

[`scripts/recover_xfce.py`](scripts/recover_xfce.py) provides manual recovery of the configuration
daemon, window manager, settings daemon, desktop and custom panel. It requires a surviving local
XFCE X11 session and X server; it does not restore applications or rebuild a terminated login.
Keep it beside `launch_xfwm4.py` and `xfce_panel_startup.py` under `~/scripts/`. No service installation
or enablement is needed.
Run as the desktop user, without sudo, from any working directory:

| Command | Purpose |
| --- | --- |
| `python3 ~/scripts/recover_xfce.py --help` | Show options and component choices |
| `python3 ~/scripts/recover_xfce.py` | Read-only diagnosis; no component or lock is created |
| `python3 ~/scripts/recover_xfce.py --component panel` | Diagnose the panel and its prerequisites |
| `python3 ~/scripts/recover_xfce.py --start` | Start missing components in dependency order |
| `python3 ~/scripts/recover_xfce.py --start --component panel` | Recover the panel and its configuration/WM/settings prerequisites |
| `python3 ~/scripts/recover_xfce.py --restart-panel` | Restart only the panel with the preserved session environment; keep its applications running |

Start with diagnosis: `running` means the existing component was verified, `absent` means it can be
considered for startup, and `blocked` means a check prevented that decision. An absent component in
diagnostic output has not been started. Add `--start` to recover all missing components, or combine
it with `--component` to select a component and its prerequisites. Selecting the panel does not
start the desktop. After recovery, run diagnosis again to inspect the resulting state.

Exit status `0` means diagnosis completed or the selected recovery completed; diagnosis can return
`0` while components are absent. Status `1` reports a refused or unconfirmed operation, and `2`
reports invalid command-line arguments. Healthy components are preserved. Unresponsive services,
ambiguous ownership or an outstanding unit block new starts. A failure stops the remaining sequence
and reports completed steps. Normal recovery never kills, replaces or rolls back components.
The explicit `--restart-panel` operation sends SIGTERM only to the verified panel through a PID
descriptor, waits for its exit, then starts its replacement. It never force-kills an unresponsive
panel. Readiness confirms
process identity and service responsiveness, not the visual state of every window or panel plugin.

The command uses the configured local/vendor xfconf daemon and the custom panel with its plugin
paths. Manual recovery disables session-manager registration for new GUI processes. It shares the
existing XFWM lock with [`launch_xfwm4.py`](scripts/launch_xfwm4.py), including while other components
are starting. Direct launches and D-Bus activation remain outside that cooperative lock.

New components use a distinct transient `.scope` for each attempt. A component's exit leaves its
applications running, and a later recovery can create another scope. Do not stop the whole scope
to restart the panel: use `--restart-panel`. Inspect the exact scope reported by an error with
`systemctl --user status UNIT`; command output goes to `journalctl --user -t UNIT`.

On `--start` or `--restart-panel`, old recovery `.service` units are authenticated and protected
with a runtime-only `KillMode=process`/`Restart=no` override before any explicit panel restart.
This migration preserves their existing processes. New launches use scopes, not this legacy policy.
No unit is enabled for login, and the scripts do not modify saved XFCE sessions.

The complete environment is captured from a verified original session client and saved privately
under the user's runtime directory, bound to the login's session-manager PID and start time.
Later recoveries reuse that snapshot even after the original clients exit. If neither a valid
snapshot nor an original client remains, recovery refuses rather than inventing a partial
environment. Pending launch receipts prevent duplicate attempts after uncertain startup; inspect
the reported scope before retrying. Do not delete a pending receipt to bypass that check.

Automated desktop tests use isolated fixtures. Opt-in process-lifecycle tests use disposable
Python processes and systemd units, without starting X clients:
`cd ~/scripts && XFCE_RECOVERY_SYSTEMD_TESTS=1 poetry run python -B -m unittest test_launch_xfwm4.ScopeLifecycleTests`.
Development tests do not restart the real desktop.

#### Prevent panel layout resets at login

A panel XML can inherit essential properties from Linux Mint's system defaults. If an early
notification activates Xfconf before the graphical session supplies its configuration search path,
those inherited values are missing and the panel can import generic defaults over the user's
layout. Restoring the XML alone does not repair the next login's environment.

[`scripts/xfce_panel_startup.py`](scripts/xfce_panel_startup.py) repairs the existing local-build
setup: its D-Bus entry starts the same daemon with the Mint configuration path, and its recognized
autostart entry stops killing and relaunching Xfconf. The settings/panel startup sequence remains.
Manual recovery recognizes this exact environment overlay while retaining its executable and
session checks. Unknown launch commands are refused instead of rewritten.

Run as the desktop user without sudo. The repair requires the existing local Xfconf executable,
Mint defaults and GLib; it installs no packages. It saves private original launcher bytes and
metadata under `~/.local/state/xfce-panel-startup/`. The generated launchers contain paths for the
current account; reusable source stays portable.

```bash
python3 ~/scripts/xfce_panel_startup.py status
python3 ~/scripts/xfce_panel_startup.py apply
```

`status` is read-only. `apply` is repeatable, verifies its writes, and changes only startup files;
it does not restart running applications or restore the panel XML. A currently running daemon
retains its old environment. Reboot to exercise the repaired activation. If the panel layout is
already damaged, prepare the controlled restoration below before that reboot.

For a one-boot diagnosis, use
[`scripts/diagnose_xfce_panel_boot.py`](scripts/diagnose_xfce_panel_boot.py), kept beside
`xfce_panel_startup.py`. Capture additionally requires the installed `strace`. Preparation saves a
fresh private baseline and prints a run identifier; it does not install hooks. To observe without
restoring anything, omit the restoration option. To restore the committed panel XML, explicitly
select the desired Git revision:

```bash
python3 ~/scripts/diagnose_xfce_panel_boot.py prepare --restore-from-git HEAD
```

Preparation pins the commit and XML checksum; later changes to `HEAD` do not change that snapshot.
Alternatively, use `--expected-xml PATH` with a saved panel XML. Inspect the selected revision or
file before activating. Replace `RUN_ID` below with the identifier printed by preparation:

```bash
python3 ~/scripts/diagnose_xfce_panel_boot.py activate RUN_ID
python3 ~/scripts/diagnose_xfce_panel_boot.py status RUN_ID
```

Activate in the same boot as preparation, then reboot normally. On the first captured activation
in the next boot, the tool backs up the then-current XML and restores the pinned XML once, before
the daemon reads it. Other launches cannot repeat restoration. A durable uncertain/interrupted
receipt is not retried automatically. Logging or tracer failure reports an error and starts the
original daemon; it does not prove capture succeeded. Instrumentation can change login timing.

After login, leave the panel unchanged while inspecting the run directory printed by `status`.
The launch JSON contains the configuration-environment allowlist, boot identity, PID and XML hash;
XML snapshots and targeted syscall traces show the loading/persistence sequence. Confirm the first
daemon's Mint search path, reads of the Mint defaults, successful restoration when requested, and
the intended layout. A later daemon's environment alone does not prove the first one was correct.
Raw captures and backups are private and remain outside Git. The tracked tests use synthetic XML.

Remove the temporary hooks after collecting the result:

```bash
python3 ~/scripts/diagnose_xfce_panel_boot.py cleanup RUN_ID
python3 ~/scripts/xfce_panel_startup.py status
python3 ~/scripts/recover_xfce.py --component panel
```

Cleanup disarms restoration, restores the exact pre-capture launchers, detaches only identified
diagnostic tracers and retains evidence. When capture was prepared after `apply`, cleanup preserves
the permanent repair. It never changes the panel XML or terminates the daemon. Only one capture
may be active. While its wrapper is installed, manual recovery can refuse the unfamiliar D-Bus
command: **clean up capture first, then run manual recovery**. Keep the scripts installed until
cleanup completes.

To remove the permanent repair, clean up any active capture first, then run
`python3 ~/scripts/xfce_panel_startup.py undo`. This restores the saved startup entries and can
reintroduce the original reset on later logins; it does not undo the restored layout. A conflicting
user edit stops replacement and reports the affected file. Preserve the private transaction state
and reconcile that edit rather than deleting state or forcing an overwrite. Partial apply/undo
records show their phase; rerunning is safe only while launcher contents still match that
transaction's before/after versions. Before updating the scripts, clean up active capture and keep
the repair and recovery helpers together; `apply` refuses a candidate that differs from saved
transaction state instead of silently replacing its baseline.

Portable checks run in the repository's normal test gate. Installed-Xfconf integration is opt-in on
the Mint/local-build host and uses a disposable home and private D-Bus, never the live desktop:

```bash
cd ~/scripts
XFCE_PANEL_INTEGRATION_TESTS=1 poetry run python -B -m pytest tests/test_xfce_panel_integration.py -v
```

#### Shared XFWM launcher

[`scripts/launch_xfwm4.py`](scripts/launch_xfwm4.py) checks the active local XFCE X11 session.
Run `python3 ~/scripts/launch_xfwm4.py` for a read-only diagnosis. To start an absent window manager,
run `python3 ~/scripts/launch_xfwm4.py --start` as the desktop user, without sudo. It preserves an
existing manager and refuses ambiguous sessions, unverifiable ownership or an outstanding launch.
It currently supports one graphical session and one X screen (multiple monitors on that screen
are supported).

Startup uses the shared per-session lock, environment snapshot and attempt receipts described
above, with a distinct `xfwm4-launch-SESSION-ATTEMPT.scope` for each start. If startup is not
confirmed, inspect the reported scope and its journal identifier; the script does not retry,
replace processes or undo a partial start. The scope is collected when its last process exits.
No permanent service, timer or watcher is installed. Keep the runtime lock file in place while
the user session runs.

Creating or updating this script does not change XFCE login, saved-session restoration or restart
commands. Those paths still need deliberate integration before all XFWM starts share the lock;
direct XFWM invocations can bypass it. The existing XFWM binary and settings are retained.
`--sm-client-id` is reserved for a caller inside the verified graphical session with its matching
`SESSION_MANAGER`; recovery outside that context disables session-manager registration. Live startup
has not been exercised during development; automated tests use isolated fixtures.

#### Recover VS Code from a stuck Crashpad handler

A GPU process can exit while VS Code's Crashpad handler retains it as a traced zombie. The zygote
then waits for that process, and the main VS Code process waits for the zygote. In the observed
incident, terminating only the responsible Crashpad handler released this chain and restored the
existing windows without restarting the editor. A similar failure and recovery are described in
[Codex issue #33704](https://github.com/openai/codex/issues/33704); that report concerns the Codex
desktop app, while this recovery was observed in VS Code.

Use an external terminal to check whether a new freeze has the same signature. In the following
commands, replace `ZOMBIE_PID` and `TRACER_PID` with the numeric PIDs found during the current freeze:

1. Run `ps -C code -o pid,ppid,stat,comm` and look for a VS Code process in state `Z`.
2. Run `rg '^(State|PPid|TracerPid):' /proc/ZOMBIE_PID/status`. Confirm the zombie state and note its
   nonzero `TracerPid`.
3. Run `readlink /proc/TRACER_PID/exe` and `ps -p TRACER_PID -o pid,args`. The executable must be
   `/usr/share/code/chrome_crashpad_handler`, with the database belonging to this VS Code instance
   (normally `~/.config/Code/Crashpad`).
4. Only after confirming that match, run `kill -TERM TRACER_PID`. If this is the same failure, the
   zombie should disappear and VS Code should resume with a replacement GPU process.
5. Once the UI responds, check `code --status` and save the open work.

Do not reuse old PIDs or terminate every Crashpad process: other applications have their own handlers.
If there is no matching traced zombie, investigate the freeze separately. This is an emergency
recovery, not a permanent fix; terminating the handler does not persistently disable crash reporting.
Use the [historical performance recorders](#investigate-a-slow-period) to investigate any preceding
storage or memory pressure. A large occupied swap value alone does not identify the trigger.

#### Increase the VS Code GPU watchdog timeout

The personal launcher [`.local/share/applications/code.desktop`](.local/share/applications/code.desktop)
adds `--gpu-watchdog-timeout-seconds=120` to both normal startup and the **New Empty Window** action.
It overrides `/usr/share/applications/code.desktop` for this user without modifying the packaged
launcher. The longer timeout gives the GPU process more time to recover from temporary stalls;
it has not yet been shown to prevent recurrence and does not repair the Crashpad failure above.
A genuinely stuck GPU process can also take longer to be restarted.

To recreate the override, copy the packaged launcher to `~/.local/share/applications/code.desktop`
if no personal copy exists. When updating an existing copy, preserve its other customizations.
Set the following `Exec` keys in their respective sections, keeping all other desktop-entry keys:

```ini
[Desktop Entry]
Exec=/usr/share/code/code --gpu-watchdog-timeout-seconds=120 %F

[Desktop Action new-empty-window]
Exec=/usr/share/code/code --gpu-watchdog-timeout-seconds=120 --new-window %F
```

Validate the launcher and refresh the user desktop database:

```bash
#!/usr/bin/env bash
set -euo pipefail
desktop-file-validate ~/.local/share/applications/code.desktop
update-desktop-database ~/.local/share/applications
```

Save the open work, exit **all** VS Code windows, and launch it again through the updated menu entry.
Opening another window or using **Reload Window** does not reconfigure an already running instance.
For a terminal launch, use `code --gpu-watchdog-timeout-seconds=120`; the desktop override does not
change plain `code` invocations. This option is a startup argument, not a setting loaded from `.env`.

To undo the timeout override, remove the argument from both `Exec` lines, validate and refresh the
desktop database again, then fully exit and reopen VS Code. When refreshing the personal launcher
after a package update, preserve the argument in both actions if the workaround is still wanted.

#### Recover Chrome from a stuck Crashpad handler

Chrome can suffer the same traced-zombie blockage described for
[VS Code](#recover-vs-code-from-a-stuck-crashpad-handler). In the observed Chrome incident, its
Crashpad handler retained an exited child, the zygote waited for that child, and the main browser
waited for a socket response. Terminating only that handler released the zombie and unblocked the
existing browser process. This handler belongs to Chrome, independently of Ubuntu's Apport service.

Use an external terminal and identify the processes again for each freeze. Replace `ZOMBIE_PID`
and `TRACER_PID` below with the numeric PIDs from the current incident:

1. Run `ps -C chrome -o pid,ppid,stat,comm` and look for a process in state `Z`.
2. Run `rg '^(State|PPid|TracerPid):' /proc/ZOMBIE_PID/status`. Confirm the zombie state and a nonzero
   `TracerPid`.
3. Run `readlink /proc/TRACER_PID/exe` and `ps -p TRACER_PID -o pid,args`. For the installed Google
   Chrome package, the handler is `/opt/google/chrome/chrome_crashpad_handler`. Verify that its
   `--database` belongs to the affected profile, normally `~/.config/google-chrome/Crash Reports`.
4. Only after confirming that match, run `kill -TERM TRACER_PID`. Check that the zombie disappears,
   the browser responds, and existing tabs remain available.

Do not reuse a historical PID, terminate the main browser, or kill all Crashpad handlers. If this
signature is absent, investigate the freeze separately. The handler termination is an emergency
recovery; it does not fix the original stall or persistently disable crash reporting. A full Chrome
restart starts its crash-reporting handler again. Use the
[historical performance recorders](#investigate-a-slow-period) to investigate preceding I/O or swap
pressure.

#### Increase the Chrome GPU watchdog timeout

The personal launcher `~/.local/share/applications/google-chrome.desktop`
sets `--gpu-watchdog-timeout-seconds=120` for normal startup, a new window, and an incognito window.
The personal XFCE helper `~/.local/share/xfce4/helpers/google-chrome.desktop`
also adds it when XFCE launches its preferred browser with `WebBrowser=google-chrome` in
`~/.config/xfce4/helpers.rc`. These user overrides preserve the packaged files under `/usr/share`.
The personal files remain local and ignored by Git; this runbook is the versioned recreation guide.

To recreate the overrides, create the personal parent directories if needed and copy each packaged
file only when its personal copy does not exist:

| Packaged file | Personal copy |
| --- | --- |
| `/usr/share/applications/google-chrome.desktop` | `~/.local/share/applications/google-chrome.desktop` |
| `/usr/share/xfce4/helpers/google-chrome.desktop` | `~/.local/share/xfce4/helpers/google-chrome.desktop` |

Preserve other customizations when updating an existing copy. Set these launcher keys:

```ini
[Desktop Entry]
Exec=/usr/bin/google-chrome-stable --gpu-watchdog-timeout-seconds=120 %U

[Desktop Action new-window]
Exec=/usr/bin/google-chrome-stable --gpu-watchdog-timeout-seconds=120

[Desktop Action new-private-window]
Exec=/usr/bin/google-chrome-stable --gpu-watchdog-timeout-seconds=120 --incognito
```

In the XFCE helper's `[Desktop Entry]` section, keep the remaining keys and set:

```ini
X-XFCE-Commands=%B --gpu-watchdog-timeout-seconds=120;
X-XFCE-CommandsWithParameter=%B --gpu-watchdog-timeout-seconds=120 "%s";
```

Validate the application launcher and refresh the user desktop database:

```bash
#!/usr/bin/env bash
set -euo pipefail
desktop-file-validate ~/.local/share/applications/google-chrome.desktop
update-desktop-database ~/.local/share/applications
```

Save work in open tabs, fully exit Chrome, and reopen it through the updated launcher or XFCE browser
shortcut. Ensure background Chrome processes have also exited; opening another window in the same
running browser does not apply new startup arguments. Check `chrome://version` for the argument in
**Command Line** after relaunch. For a direct terminal launch, use
`google-chrome --gpu-watchdog-timeout-seconds=120`; plain terminal commands do not use these overrides.
This is a startup argument, not a `.env` setting. It gives the GPU watchdog more time before recovery,
but does not fix memory pressure or the Crashpad blockage and can delay recovery from a real GPU hang.

To undo, remove the argument from all three launcher `Exec` keys and both XFCE helper command keys,
refresh the desktop database, then fully exit and reopen Chrome. Preserve the argument when refreshing
these personal copies after package updates if the workaround is still needed.

#### Prevent memory-exhaustion lockups with earlyoom

This configuration allows normal swap usage and intervenes only when available
RAM and free swap are simultaneously close to exhaustion:

| Action | Available RAM | Free swap |
| --- | ---: | ---: |
| `SIGTERM` | 5% | 4% |
| `SIGKILL` | 4% | 3% |

Install `earlyoom`:

```bash
#!/usr/bin/env bash
set -euo pipefail

sudo apt update
sudo apt install earlyoom
```

Edit the service configuration with `sudoedit /etc/default/earlyoom` and set:

```text
EARLYOOM_ARGS="-m 5,4 -s 4,3 -r 60 --prefer (^|/)(pytest)$ --avoid (^|/)(sshd|ssh|tmux.*)$"
```

The two thresholds for each action must be reached together. `--prefer` makes
`pytest` a preferred victim, while `--avoid` makes `sshd`, `ssh`, and `tmux`
less likely victims. These options influence victim selection but do not provide
absolute protection. Do not add quotes around the regular expressions inside
`EARLYOOM_ARGS`; systemd expands this variable without shell quote processing.

Keep `earlyoom` responsive under memory pressure by running
`sudo systemctl edit earlyoom` and adding:

```ini
[Service]
OOMScoreAdjust=-100
Nice=-20
```

Apply and verify the configuration:

```bash
#!/usr/bin/env bash
set -euo pipefail

sudo systemctl daemon-reload
sudo systemctl enable earlyoom
sudo systemctl restart earlyoom
sudo systemctl status earlyoom --no-pager --full
sudo journalctl -u earlyoom -n 30 --no-pager
systemctl show earlyoom --property=Nice --property=OOMScoreAdjust
```

The startup log should report the configured RAM and swap thresholds. See the
[official earlyoom configuration documentation](https://github.com/rfjakob/earlyoom#configuration-file)
for all supported options.

Disable Google Chrome/Firefox hardware acceleration:
1. https://www.lifewire.com/hardware-acceleration-in-chrome-4125122
1. https://support.mozilla.org/en-US/kb/hardware-acceleration-and-windowblinds-crash
1. https://superuser.com/questions/18609/changing-firefox-tab-cycle-order
1. https://superuser.com/questions/1318336/how-to-disable-ctrlq-shortcut-in-firefox-on-linux

Add `GRUB_CMDLINE_LINUX="i915.enable_rc6=0"` to `/etc/default/grub`:
1. https://unix.stackexchange.com/questions/401746/drm-i915-resetting-chip-after-gpu-hang
1. https://askubuntu.com/questions/857123/how-to-tweak-intel-hd-graphics-on-ubuntu-16-04
1. https://bugs.freedesktop.org/show_bug.cgi?id=104522
1. https://bugs.freedesktop.org/show_bug.cgi?id=104520
1. https://bbs.archlinux.org/viewtopic.php?id=232551
1. https://forum.manjaro.org/t/i915-gpu-hang-solved/37200
1. https://bugs.freedesktop.org/show_bug.cgi?id=108614
```
GRUB_CMDLINE_LINUX="i915.enable_rc6=0 i915.semaphores=0"
# after changing this, run
# sudo update-grub
```

1. https://unix.stackexchange.com/questions/408582/how-to-disable-hardware-acceleration-in-linux
   * **`vim /etc/X11/xorg.conf.d/disable-gpu.conf`**
   * **`vim /etc/X11/xorg.conf.d/90-disable-gpu.conf`**
   ```shell
   Section "Extensions"
       Option "GLX" "Disable"
       Option "DRI2" "Disable"
       Option "DRI3" "Disable"
   EndSection
   ```
   * **`/var/log/sysinfo`**
   ```
   Oct 18 14:26:37 evandro-pc kernel: [309258.854944] [drm] GPU HANG: ecode 9:0:0x89b0929b, in twinkle [12478], reason: Hang on rcs0, action: reset
   Oct 18 14:26:37 evandro-pc kernel: [309258.854956] i915 0000:00:02.0: Resetting rcs0 after gpu hang
   Oct 18 14:26:38 evandro-pc kernel: [309260.071284] [drm:gen8_reset_engines [i915]] *ERROR* rcs0: reset request timeout
   Oct 18 14:26:38 evandro-pc kernel: [309260.071330] i915 0000:00:02.0: Resetting chip after gpu hang
   Oct 18 14:26:39 evandro-pc kernel: [309261.286980] [drm:gen8_reset_engines [i915]] *ERROR* rcs0: reset request timeout
   Oct 18 14:26:39 evandro-pc kernel: [309261.287024] [drm:i915_reset [i915]] *ERROR* Failed to reset chip: -5
   Oct 18 14:26:40 evandro-pc xdg-desktop-por[22547]: xdg-desktop-portal-gtk: Fatal IO error 11 (Resource temporarily unavailable) on X server :0.0.
   ```


#### Fix Skype Crash

1. Edit the standard skype start menu shortcut with `Menu Editor` to:
   ```
   /usr/bin/skypeforlinux %U --disable-gpu
   ```
1. Edit the `snap` start menu shortcut with `Menu Editor` to:
   ```
   env BAMF_DESKTOP_FILE_HINT=/var/lib/snapd/desktop/applications/skype_skypeforlinux.desktop /snap/bin/skype --disable-gpu %U
   ```
1. Edit the file `/var/lib/snapd/desktop/applications/skype_skypeforlinux.desktop` to:
   ```
   [Desktop Entry]
   X-SnapInstanceName=skype
   Name=Skype
   Comment=Skype Internet Telephony
   Exec=env BAMF_DESKTOP_FILE_HINT=/var/lib/snapd/desktop/applications/skype_skypeforlinux.desktop /snap/bin/skype --disable-gpu %U
   Icon=/snap/skype/66/meta/gui/skypeforlinux.png
   ...
   ```


### Limit Docker storage growth

This configuration keeps private BuildKit cache at no more than 50 GB and removes Docker images
older than 90 days when no running or stopped container depends on them. It never removes
containers, volumes, or networks.

The BuildKit limit does not include layers shared with Docker images. Therefore,
`docker system df` may show more than 50 GB under `Build Cache` even when the private,
reclaimable portion is below the limit.

Open `/etc/docker/daemon.json` with `sudoedit /etc/docker/daemon.json`. Add the following
top-level key while preserving all existing keys:

```json
"builder": {
    "gc": {
        "enabled": true,
        "defaultKeepStorage": "50GB"
    }
}
```

Remember to add a comma between this key and adjacent top-level keys. Validate the complete JSON
before restarting Docker:

```text
sudo dockerd --validate --config-file=/etc/docker/daemon.json
```

The native garbage-collection setting takes effect after the next Docker daemon restart. Do not
restart a busy daemon without first checking the running containers. The daily maintenance below
enforces the same limit without requiring an immediate restart.

Create `/usr/local/sbin/docker-prune-old-images` with
`sudoedit /usr/local/sbin/docker-prune-old-images`:

```bash
#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 0 ]]; then
    printf 'Error: This command does not accept arguments.\n' >&2
    exit 2
fi

CUTOFF_SECONDS="$(date --date='90 days ago' +%s)"
IMAGE_IDS="$(docker image ls --all --quiet --no-trunc)"
REMOVED_REFERENCES=0
declare -A SEEN_IMAGE_IDS=()

while IFS= read -r IMAGE_ID; do
    if [[ -z "${IMAGE_ID}" ]] || [[ -n "${SEEN_IMAGE_IDS[${IMAGE_ID}]+set}" ]]; then
        continue
    fi
    SEEN_IMAGE_IDS["${IMAGE_ID}"]=1

    if ! CREATED_AT="$(docker image inspect --format '{{.Created}}' "${IMAGE_ID}")"; then
        printf 'Warning: Image %s disappeared before it could be inspected.\n' "${IMAGE_ID}" >&2
        continue
    fi
    CREATED_SECONDS="$(date --date="${CREATED_AT}" +%s)"
    if (( CREATED_SECONDS >= CUTOFF_SECONDS )); then
        continue
    fi

    CONTAINER_IDS="$(docker container ls --all --quiet --filter "ancestor=${IMAGE_ID}")"
    if [[ -n "${CONTAINER_IDS}" ]]; then
        continue
    fi

    if ! IMAGE_TAGS="$(docker image inspect --format '{{range .RepoTags}}{{println .}}{{end}}' "${IMAGE_ID}")"; then
        printf 'Warning: Image %s disappeared before its tags could be inspected.\n' "${IMAGE_ID}" >&2
        continue
    fi

    if [[ -z "${IMAGE_TAGS}" ]]; then
        if docker image rm "${IMAGE_ID}"; then
            ((REMOVED_REFERENCES += 1))
        else
            printf 'Warning: Docker refused to remove image %s.\n' "${IMAGE_ID}" >&2
        fi
        continue
    fi

    while IFS= read -r IMAGE_TAG; do
        if [[ -z "${IMAGE_TAG}" ]]; then
            continue
        fi
        if docker image rm "${IMAGE_TAG}"; then
            ((REMOVED_REFERENCES += 1))
        else
            printf 'Warning: Docker refused to remove image reference %s.\n' "${IMAGE_TAG}" >&2
        fi
    done <<< "${IMAGE_TAGS}"
done <<< "${IMAGE_IDS}"

printf 'Removed %d Docker image reference(s) older than 90 days.\n' "${REMOVED_REFERENCES}"
```

Make the script executable:

```text
sudo chmod 0755 /usr/local/sbin/docker-prune-old-images
```

The script checks image creation time, searches all containers using Docker's `ancestor` filter,
and removes each eligible tag without `--force`. Docker can therefore still refuse removal if an
image becomes referenced while maintenance is running.

Create `/etc/systemd/system/docker-storage-maintenance.service` with
`sudoedit /etc/systemd/system/docker-storage-maintenance.service`:

```ini
[Unit]
Description=Limit Docker build cache and prune old unused images
Documentation=https://docs.docker.com/build/cache/garbage-collection/ https://docs.docker.com/reference/cli/docker/image/prune/
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
ExecStart=/usr/bin/docker buildx prune --force --max-used-space 50GB
ExecStart=/usr/local/sbin/docker-prune-old-images
Nice=10
IOSchedulingClass=idle
IOSchedulingPriority=7
```

Create `/etc/systemd/system/docker-storage-maintenance.timer` with
`sudoedit /etc/systemd/system/docker-storage-maintenance.timer`:

```ini
[Unit]
Description=Run Docker storage maintenance daily

[Timer]
OnCalendar=daily
Persistent=true
RandomizedDelaySec=30m
AccuracySec=1m

[Install]
WantedBy=timers.target
```

`OnCalendar=daily` schedules maintenance after midnight, and `RandomizedDelaySec=30m` spreads the
start across the following 30 minutes. `Persistent=true` runs a missed maintenance after the next
boot. CPU and disk I/O priorities are reduced so maintenance interferes less with other work.

Validate and enable the automation:

```text
bash -n /usr/local/sbin/docker-prune-old-images
sudo systemd-analyze verify /etc/systemd/system/docker-storage-maintenance.service /etc/systemd/system/docker-storage-maintenance.timer
sudo systemctl daemon-reload
sudo systemctl enable --now docker-storage-maintenance.timer
```

Run the maintenance immediately and inspect its status:

```text
sudo systemctl start docker-storage-maintenance.service
sudo systemctl list-timers docker-storage-maintenance.timer --all --no-pager
sudo journalctl -u docker-storage-maintenance.service -n 100 --no-pager
sudo docker system df
```

References:

1. https://docs.docker.com/build/cache/garbage-collection/
1. https://docs.docker.com/reference/cli/docker/buildx/prune/
1. https://docs.docker.com/reference/cli/docker/image/prune/


### To list all programs using a given port

```
sudo netstat -tulpn | grep 5060
```
1. https://www.cyberciti.biz/faq/what-process-has-open-linux-port/


### Install Sublime Text

1. https://www.sublimetext.com/3
1. Install StudioChannel:
   1. https://github.com/evandrocoan/ITE#installation-go-to-top
   1. `https://raw.githubusercontent.com/evandrocoan/StudioChannel/master/channel.json`
1. https://forum.sublimetext.com/t/multiple-sublime-processes-with-different-environment/34575

Setup it to start maximized with:
1. [.local/bin/](.local/bin/)
1. [.local/bin/open_maximized.sh](.local/bin/open_maximized.sh)
1. [.local/bin/SublimeTextMaximazed.sh](.local/bin/SublimeTextMaximazed.sh)


### Enable hibernation

It will take you computer from 10 to 30 minutes to come out from the hibernation.
To speed things up, you need to install an SSD drive of 16 or 32 GB,
depending on how much memory do you use.
Remember,
the SWAP partition must hold all you RAM memory,
including the actual virtual memory already on the SWAP partition.

1. Set swap file size to 20GG on the next step tutorial
1. https://forums.linuxmint.com/viewtopic.php?f=42&t=284100 [GUIDE] How to hibernate to a swap file in Linux Mint 19.x
1. https://forums.linuxmint.com/viewtopic.php?t=273202 How to enable hibernation with swap partion on Linux Mint 19
1. https://askubuntu.com/questions/33697/how-do-i-add-swap-after-system-installation
1. https://askubuntu.com/questions/343268/how-to-use-manual-partitioning-during-installation
1. https://www.cyberciti.biz/faq/linux-check-swap-usage-command/
1. https://askubuntu.com/questions/562153/can-swap-be-on-a-different-disk
1. https://askubuntu.com/questions/180730/how-do-i-restore-a-swap-partition-i-accidentally-deleted
1. https://www.cyberciti.biz/faq/linux-add-a-swap-file-howto/

#### Ubuntu 20.04 (with encrypted root partition and swap file)

1. `findmnt -no UUID -T /swapfile30GB`
1. `sudo filefrag -v /swapfile30GB` (take the first `1626112`)
   ```
   Filesystem type is: ef53
   File size of /swapfile is 8589934592 (2097152 blocks of 4096 bytes)
    ext:     logical_offset:        physical_offset: length:   expected: flags:
      0:        0..    6143:    1626112..   4980735:   6144:
      1:     6144..    8191:    4982784..   4984831:   2048:    4980736:
   ```
1. `sudo vim /etc/default/grub`
   ```
   GRUB_CMDLINE_LINUX_DEFAULT="..... resume=UUID=8a45acb0-cc70-4a0d-a41c-f39e1676148f resume_offset=1626112"
   ```
1. `sudo update-grub`
1. `sudo vim /etc/initramfs-tools/conf.d/resume`
   ```
   RESUME=UUID=8a45acb0-cc70-4a0d-a41c-f39e1676148f resume_offset=1626112
   ```
1. `sudo update-initramfs -c -k all`
1. `sudo reboot`
1. `sudo systemctl hibernate`
1. `sudo systemctl status systemd-hibernate.service`
1. https://www.linuxuprising.com/2021/08/how-to-enable-hibernation-on-ubuntu.html

1. `sudo vim /etc/polkit-1/localauthority/50-local.d/com.ubuntu.desktop.pkla`
   ```
   [Enable hibernate in upower]
   Identity=unix-user:*
   Action=org.freedesktop.upower.hibernate
   ResultActive=yes

   [Enable hibernate in logind]
   Identity=unix-user:*
   Action=org.freedesktop.login1.hibernate;org.freedesktop.login1.handle-hibernate-key;org.freedesktop.login1;org.freedesktop.login1.hibernate-multiple-sessions;org.freedesktop.login1.hibernate-ignore-inhibit
   ResultActive=yes
   ```
1. `vim ~/.local/share/applications/hibernate.desktop`
   ```
   [Desktop Entry]
   Type=Application
   Name=Hibernate desktop
   GenericName=Hibernate desktop
   Comment=Enter hibernation
   NoDisplay=false
   Icon=drive-multidisk
   Exec=systemctl hibernate
   Terminal=true
   Categories=System;Utility;Settings;
   ```
1. `sudo vim /etc/systemd/sleep.conf`
   ```
   [Sleep]
   # suspend=hybrid-sleep
   SuspendMode=suspend
   SuspendState=disk
   # hibernate=hybrid-sleep
   HibernateMode=suspend
   HibernateState=disk
   ```
   1. `sudo systemctl hybrid-sleep` suspends the system both to RAM and disk, so a complete power loss does not result in lost data. This mode is also called suspend to both.
   1. `sudo systemctl suspend-then-hibernate` initially suspends the system to RAM and if it is not interrupted within the delay specified by HibernateDelaySec in systemd-sleep.conf(5), then the system will be woken using an RTC alarm and hibernated.
   1. https://wiki.archlinux.org/title/Power_management#Suspend_and_hibernate


### Disable Suspention/Hibernation Wake Up

By default almost any device can wake up your computer.
To disable this:

1. `sudo apt install acpitool`
1, Create the file `vim /etc/systemd/system/wakeup-events.service`
   ```
   [Unit]
   Description=Disable wakeup events on startup

   [Service]
   Type=oneshot
   ExecStart=/bin/bash /home/yourusername/scripts/wakeup-events.sh

   [Install]
   WantedBy=multi-user.target
   ```
1. And run `sudo systemctl enable wakeup-events`
   ```
   Created symlink /etc/systemd/system/multi-user.target.wants/wakeup-events.service → /etc/systemd/system/wakeup-events.service.
   ```
   1. https://forums.linuxmint.com/viewtopic.php?t=290225 - How to disable wakeup on lid open event? [SOLVED]
   1. https://unix.stackexchange.com/questions/52643/how-to-disable-auto-suspend-when-i-close-laptop-lid/52645

1. Use `sudo journalctl -u systemd-logind.service -f` to see login events
   ```
   Dec 10 20:45:11 MOBDEV-016 systemd-logind[172521]: Lid closed.
   Dec 10 20:45:16 MOBDEV-016 systemd-logind[172521]: Lid opened.
   Dec 10 20:46:04 MOBDEV-016 systemd-logind[172521]: New session c1 of user root.
   Dec 10 20:53:47 MOBDEV-016 systemd-logind[172521]: Power key pressed.
   Dec 10 20:54:20 MOBDEV-016 systemd-logind[172521]: Operation 'sleep' finished.
   Dec 10 21:02:15 MOBDEV-016 systemd-logind[172521]: Power key pressed.
   ```
1. Edit `vim /etc/UPower/UPower.conf` and set `IgnoreLid=true`
   1. `service upower restart`
   1. https://askubuntu.com/questions/15520/how-can-i-tell-ubuntu-to-do-nothing-when-i-close-my-laptop-lid
1. `grep . /sys/bus/usb/devices/*/power/wakeup`
   1. `echo disabled > /sys/bus/usb/devices/usb8/power/wakeup`


### Disable systemctl power options

If you got a black screen after suspend the computer or locking the session and unlocking,
you got the following problem:
1. https://ubuntuforums.org/showthread.php?t=2392824
1. https://bbs.archlinux.org/viewtopic.php?id=249053
1. https://github.com/the-cavalry/light-locker/issues/126 - Painful "You'll be redirected to the unlock dialog in a few seconds" - Does it have to be there?
1. https://askubuntu.com/questions/1133341/xubuntu-18-10-light-locker-wrong-behavior

Never use `dm-tool lock`!

1. `sudo vim /etc/systemd/logind.conf`
1. `sudo systemctl restart systemd-logind.service`
1. Configure systemd to handle suspend. (Do not use xfce4-power-manager)
   ```shell
   #  This file is part of systemd.
   #
   #  systemd is free software; you can redistribute it and/or modify it
   #  under the terms of the GNU Lesser General Public License as published by
   #  the Free Software Foundation; either version 2.1 of the License, or
   #  (at your option) any later version.
   #
   # Entries in this file show the compile time defaults.
   # You can change settings by editing this file.
   # Defaults can be restored by simply deleting this file.
   #
   # See logind.conf(5) for details.
   [Login]
   HandlePowerKey=ignore
   HandleSuspendKey=ignore
   HandleHibernateKey=ignore
   HandleLidSwitch=ignore
   HandleLidSwitchExternalPower=ignore
   HandleLidSwitchDocked=ignore
   # -->
   # IdleAction=suspend
   # IdleActionSec=30min
   HandlePowerKey=suspend
   HandleSuspendKey=suspend
   HandleHibernateKey=ignore
   HandleLidSwitch=ignore
   HandleLidSwitchExternalPower=ignore
   HandleLidSwitchDocked=ignore
   ```
1. ~Add `/usr/bin/light-locker` to run on system start up (`Settings -> Sessions and Start up -> Application Auto Start -> (login)`)~
1. `xfconf-query -c xfce4-session -p /general/LockCommand`
1. ~`xfconf-query -c xfce4-session -p /general/LockCommand -s "light-locker-command --lock"`~
1. `xfconf-query -c xfce4-session -p /general/LockCommand -s ""`
1. `sudo apt-get install xfce4-screensaver xscreensaver`
1. `sudo vim /usr/bin/xflock4`
   ```sh
   ...
   # "dm-tool switch-to-greeter" \
   # "light-locker-command --lock" \
   # Remove 'xfce4-screensaver-command' because it does not turn screen off as xscreensaver-command -lock!
   #    "xfce4-screensaver-command --lock" \
   # turn the screen off continually because xfce4-screensaver-command does not turn it off again
   # xfce4-screensaver-command --lock && { while true; do xset dpms force off; sleep 50; done; }

   for lock_cmd in \
       "$LOCK_CMD" \
       "xscreensaver-command -lock" \
       "gnome-screensaver-command --lock" \
       "mate-screensaver-command --lock" \
       ""
   do
   ...
   ```


### Disable suspend on lock screen

1. `sudo -u gdm dbus-launch gsettings set org.gnome.settings-daemon.plugins.power sleep-inactive-ac-type 'nothing'`
1. https://askubuntu.com/questions/1101043/prevent-sleep-suspend-when-not-logged-in-to-a-specific-account


### Turn builtin monitor on/off

1. `xrandr --listmonitors` (to see monitors names)
1. `xrandr --output eDP-1 -off` (turn `eDP-1` off)
1. `xrandr --output eDP-1 --auto` (turn `eDP-1` on)
1. https://askubuntu.com/questions/62858/turn-off-monitor-using-command-line
1. https://askubuntu.com/questions/512192/turn-monitor-back-on-after-xrandr


### Extension Swap Partition/File

Instead of expanding a SWAP partition, just create a swap file instead!

1. sudo swapon --show
   ```
   NAME      TYPE      SIZE USED PRIO
   /dev/sda2 partition 1.9G   0B   -2
   ```
1. `sudo fallocate -l 1G /swapfile`
1. `sudo chmod 600 /swapfile`
1. `sudo mkswap /swapfile`
1. `sudo swapon /swapfile`
1. `sudo nano /etc/fstab`
1. And paste the following line:
   ```
   /swapfile swap swap defaults 0 0
   ```
1. `sudo swapon --show`
   ```
   NAME      TYPE  SIZE   USED PRIO
   /swapfile file 1024M 507.4M   -1
   ```
1. `sudo free -h`
1. https://linuxize.com/post/how-to-add-swap-space-on-ubuntu-18-04/


### Screenkey/peek recorder

1. `sudo apt install peek`
1. `git clone https://gitlab.com/screenkey/screenkey`
1. `cd screenkey`
1. `sudo ./setup.py install`
1. Fix the Whisker Menu shortcut (the `.desktop` file is installed inside the Python egg, not in the standard path):
   ```bash
   cp /usr/local/lib/python3.*/dist-packages/screenkey-*.egg/share/applications/screenkey.desktop ~/.local/share/applications/
   update-desktop-database ~/.local/share/applications/
   ```
   Then right-click the Whisker Menu → **Reload Applications**.
1. `screenkey; peek`


### ksuperkey

1. Clone and install https://github.com/hanschen/ksuperkey with `make` and `sudo make install`
1. Remove the `Super+L` to `xfce4-popup-whiskermenu` on `All Settings -> Keyboard -> Applications Shortcuts` and add it to `Super_L|m`
1. Then, run the command `ksuperkey -e 'Super_L=Super_L|m'` on system startup.

Enable super user account login with `su`:
```sh
sudo passwd root

# https://askubuntu.com/questions/20450/disable-root-account-in-ubuntu
sudo passwd -l root
```


### Disable auto update pop up

1. `sudo vim /etc/apt/apt.conf.d/99update-notifier`
1. Add `#` in front of `DPkg::Post-Invoke {"if ...`
1. https://askubuntu.com/questions/218755/how-to-disable-the-update-manager-popup

1. For Ubuntu, disable the annoying daily update check:
   1. `systemctl disable --now apt-daily{,-upgrade}.{timer,service}`
   1. https://askubuntu.com/questions/1059971/disable-updates-from-command-line-in-ubuntu-16-04


### Disable pmproxy eating 100% CPU

1. `tail -F /var/log/pcp/pmproxy/pmproxy.log`
1. `sudo /usr/lib/pcp/bin/pmproxy stop`
1. `sudo apt-get install systemd`
1. `sudo systemctl disable pmcd.service`
1. `sudo systemctl disable pmlogger.service`
1. `sudo mv /usr/lib/pcp/bin/pmproxy{,old}`
1. `sudo killall -9 pmproxy`
1. https://github.com/systemd/systemd/pull/15928 - warn on KillMode=none, inform about left-over processes on stop and warn about sysv services
1. https://linux.die.net/man/1/pmproxy
1. https://man7.org/linux/man-pages/man1/pmproxy.1.html
1. https://man7.org/linux/man-pages/man1/pcpintro.1.html


### Restart audio interface

1. `pulseaudio -k && sudo alsa force-reload && sleep 2 && pulseaudio -k && sudo alsa force-reload`
1. `sudo killall pulseaudio && sudo alsa force-reload && sleep 2 && sudo killall pulseaudio && sudo alsa force-reload`
1. https://askubuntu.com/questions/15223/how-can-i-restart-pulseaudio-without-having-to-logout


### Ksysguard & others

Add ppa repositories:
```
sudo add-apt-repository ppa:sporkwitch/autokey &&
sudo add-apt-repository ppa:hluk/copyq &&
sudo apt update
```

Install stuff:
```
sudo apt install build-essential autokey-gtk copyq mtp-tools gmtp imwheel openssh-server;
sudo apt-get install nethogs python3 python-pip python3-pip;
sudo apt-get install audacity thunderbird ksysguard wmctrl;
sudo apt-get install xdotool grsync unison-gtk indicator-multiload;
sudo apt-get install vim vim-gtk3 ncdu nemo glogg qps nemo-fileroller;
sudo apt-get install libc6-dbg gsmartcontrol iotop fatrace;
sudo apt-get install gnome-disk-utility speedcrunch okular;
sudo apt-get install terminator thunar-archive-plugin gparted p7zip-full;
sudo apt-get install xfce4-power-manager xfce4-systemload-plugin xfce4-screenshooter;
sudo apt-get install xfce4-terminal menulibre pinta catfish moreutils;
pip install setuptools;
pip3 install setuptools;
pip install wheel;
pip3 install wheel python-language-server;
```

1. Never ever use GIMP! It its full of crap. Use pinta instead!
1. `sudo apt-get install gnome-disks` (https://askubuntu.com/questions/500549/how-to-run-gnome-disk-utility#)
1. https://www.poweriso.com/download-poweriso-for-linux.htm
1. https://remmina.org/how-to-install-remmina/
1. `flameshot` https://github.com/lupoDharkael/flameshot/issues/11#issuecomment-397026899
1. `terminator` (to set terminator as default terminal on `nemo` file manager)
   1. `gsettings set org.cinnamon.desktop.default-applications.terminal exec 'xfce4-terminal'`
   1. https://github.com/linuxmint/nemo/issues/2091
   1. https://unix.stackexchange.com/questions/86875/determining-specific-file-responsible-for-high-i-o
1. Open `Preferred Applications` and set mailto as `thunderbird`
1. Open `Preferred Applications` and set File Manger as `nemo`
1. Open `KSysGuard` & `System Monitor` and Install KSysGuard System Monitor Tabs:
   * Hard Disk Totals - https://store.kde.org/p/1198291
   * System Load and Temps - https://store.kde.org/p/1198291
1. Open `Unisson` & `Grsync`
1. Add `System Load Monitor` widget to the main panel
1. Create keybind `,` (numpad comma), `autokey-run -p insert_dot`
   1. https://github.com/autokey/autokey
   1. Run `autokey-gtk --verbose &` for debugging it
1. https://unix.stackexchange.com/questions/192048/mount-mtp-android-device-in-linux-mint-17-1
1. https://unix.stackexchange.com/questions/389952/how-to-get-the-samsung-galaxy-s5-to-work-with-mtp-on-debian-9
1. ~Run `imwheel -b "4 5"`on system start up~
   1. ~Create `~/.imwheelrc` with:~
      * [.imwheelrc](.imwheelrc)
   1. ~https://wiki.archlinux.org/index.php/IMWheel~
      * Use `imwheel -d --debug --kill` to list windows
   1. ~Use `sudo killall -9 imwheel; sleep 2; imwheel -b "4 5"` to restart the service~
   1. ~https://askubuntu.com/questions/285689/increase-mouse-wheel-scroll-speed
   1. ~https://mintguide.org/other/643-setup-the-mouse-scroll-wheel-speed.html#sel=13:4,13:14
   1. ~Disable smooth scrolling on Google Chrome:~
      * `chrome://flags/#smooth-scrolling`
      * https://www.ghacks.net/2016/03/16/turn-off-smooth-scrolling-google-chrome/


### chroot

1. `sudo apt-get install debootstrap schroot`
1. Create an isolated environment with `chroot` (it will inherit your $HOME environment variable, etc)
   ```sh
   mkdir /myfiles/ubuntu_xenial_1604
   debootstrap --arch=amd64 xenial /myfiles/ubuntu_xenial_1604 http://archive.ubuntu.com/ubuntu/
   cp /usr/share/i18n/SUPPORTED /etc/locale.gen
   locale-gen
   dpkg-reconfigure locales
   apt-get install linux-headers-$(uname -r) gcc dialog unzip psmisc
   ```
1. `mkdir -p /myfiles/ubuntu_xenial_1604/home/$USER/`
1. Add main machine resources to chroot nested machine
   1. `mkdir -p /myfiles/ubuntu_xenial_1604/proc/`
   1. `mkdir -p /myfiles/ubuntu_xenial_1604/sys/`
   1. `mkdir -p /myfiles/ubuntu_xenial_1604/dev/pts`
   1. `sudo mount -t proc proc /myfiles/ubuntu_xenial_1604/proc/`
   1. `sudo mount -t sysfs sys /myfiles/ubuntu_xenial_1604/sys/`
   1. `sudo mount -o bind /dev /myfiles/ubuntu_xenial_1604/dev/`
   1. `sudo mount -t devpts pts dev/pts/`
   1. https://wiki.archlinux.org/index.php/Chroot
   1. https://unix.stackexchange.com/questions/98405/which-of-proc-sys-etc-should-be-bind-mounted
1. Or edit `/etc/fstab`:
   * https://askubuntu.com/questions/550348/how-to-make-mount-bind-permanent
   ```sh
   # <device>                             <dir>   <type>  <options>   <dump>  <pass>
   /myfiles/ubuntu_xenial_1604/proc/      /proc    auto    -t,proc       0      1
   /myfiles/ubuntu_xenial_1604/sys/       /sys     auto    -t,sysfs      0      1
   /myfiles/ubuntu_xenial_1604/dev/pts    /dev     auto    -t,devpts     0      1
   /myfiles/ubuntu_xenial_1604/dev/       /dev     auto    -o,bind       0      1
   ```
1. `sudo mount --bind /usr/local/something /myfiles/ubuntu_xenial_1604/mnt/something`
   * Optionally, mount something inside the new Linux
   * `sudo umount /myfiles/ubuntu_xenial_1604/mnt/something`
1. Generate a new list of sources and add them to the file **/etc/apt/sources.list**
   * https://repogen.simplylinux.ch/
   ```
   #------------------------------------------------------------------------------#
   #                            OFFICIAL UBUNTU REPOS                             #
   #------------------------------------------------------------------------------#

   ###### Ubuntu Main Repos
   deb http://55.archive.ubuntu.com/ubuntu/ xenial main restricted universe multiverse
   deb-src http://55.archive.ubuntu.com/ubuntu/ xenial main restricted universe multiverse

   ###### Ubuntu Update Repos
   deb http://55.archive.ubuntu.com/ubuntu/ xenial-security main restricted universe multiverse
   deb http://55.archive.ubuntu.com/ubuntu/ xenial-updates main restricted universe multiverse
   deb http://55.archive.ubuntu.com/ubuntu/ xenial-proposed main restricted universe multiverse
   deb http://55.archive.ubuntu.com/ubuntu/ xenial-backports main restricted universe multiverse
   deb-src http://55.archive.ubuntu.com/ubuntu/ xenial-security main restricted universe multiverse
   deb-src http://55.archive.ubuntu.com/ubuntu/ xenial-updates main restricted universe multiverse
   deb-src http://55.archive.ubuntu.com/ubuntu/ xenial-proposed main restricted universe multiverse
   deb-src http://55.archive.ubuntu.com/ubuntu/ xenial-backports main restricted universe multiverse

   ###### Ubuntu Partner Repo
   deb http://archive.canonical.com/ubuntu xenial partner
   deb-src http://archive.canonical.com/ubuntu xenial partner
   ```
1. https://help.ubuntu.com/community/BasicChroot
1. https://help.ubuntu.com/community/DebootstrapChroot


### Optionally install KDE

1. 1 GB to install
   * `sudo apt-get install kde-standard kwin-addons`
1. 28 MB to install
   * `sudo apt install budgie-desktop-environment`
1. 128 MB to install
   * http://ubuntuhandbook.org/index.php/2018/11/install-cinnamon-desktop-4-0-ubuntu-18-04/
   * `sudo apt-get install cinnamon-desktop-environment`
   * Install applets:
     1. Cinnamenu
     1. Show desktop ++
     1. Collapsible Systray
     1. System Monitor


### Hide user account from login screen

Open **/var/lib/AccountsService/users/XXX** and add:
```
[User]
SystemAccount=true
```
1. https://forums.linuxmint.com/viewtopic.php?t=212990


### Fix teamviewer not opening anymore

1. https://www.teamviewer.com/pt-br/download/linux/
1. https://community.teamviewer.com/English/discussion/95696/teamviewer-15-stopped-working-on-debian-buster
1. https://superuser.com/questions/1563951/systemd-does-not-assign-a-seat-to-my-session-when-using-nis-authentication
1. Use `systemctl edit --full systemd-logind` to disable the network restrictions in systemd-logind, by removing the `IPAddressDeny=` and `RestrictAddressFamilies=` options. (And probably `SystemCallFilter=` as well).
   1. Reboot your computer after `systemctl edit --full systemd-logind`


#### Use XPresent for XFCE black screens

When `xfwm4` hangs in NVIDIA GLX calls, desktop capture can remain black in both TeamViewer and
AnyDesk. XPresent provides an alternative synchronization method while retaining composition,
shadows and transparency. The installed `xfwm4` must have Xpresent support; `xfwm4 --version` lists
this feature when run inside the graphical session.

Run the following commands as the desktop user, without `sudo`. When connected through SSH, first
select that user's existing session bus:

```bash
export XDG_RUNTIME_DIR="/run/user/$(id -u)"
export DBUS_SESSION_BUS_ADDRESS="unix:path=$XDG_RUNTIME_DIR/bus"
```

Save XPresent as the default and keep composition enabled:

```bash
xfconf-query -c xfwm4 -p /general/vblank_mode -s xpresent
xfconf-query -c xfwm4 -p /general/use_compositing -s true
```

Xfconf persists these preferences in
[`.config/xfce4/xfconf/xfce-perchannel-xml/xfwm4.xml`](.config/xfce4/xfconf/xfce-perchannel-xml/xfwm4.xml),
so subsequent XFCE logins and reboots retain the selection. Use `xfconf-query` rather than editing
the XML while the desktop is running. Verify the saved values; expect `xpresent` and `true`:

```bash
xfconf-query -c xfwm4 -p /general/vblank_mode
xfconf-query -c xfwm4 -p /general/use_compositing
```

Saving the preference does not recover an already unresponsive window manager. That process needs
separate recovery. A session already running with `--vblank=xpresent` needs no restart just to save
the default. Reconnect through TeamViewer and check the image, mouse and keyboard; verify again
after the next normal login or reboot.

To restore the saved automatic synchronization choice while keeping composition enabled:

```bash
xfconf-query -c xfwm4 -p /general/vblank_mode -s auto
```


#### Restart TeamViewer when its graphical session becomes stale

TeamViewer can retain the removed LightDM greeter session after the desktop is unlocked. In that
state it stays online but fails to attach incoming connections to the active desktop. The watchdog
in [`scripts/teamviewer_session_watchdog.py`](./scripts/teamviewer_session_watchdog.py) follows the
TeamViewer daemon log and restarts `teamviewerd.service` when either:

- TeamViewer's selected active session is removed; or
- an incoming connection reports `Unable to get session`.

The watchdog starts reading at the end of the log, so failures from before its startup cannot cause
a restart. Restart attempts have a cooldown to prevent loops.

Install the executable as a root-owned copy, then install and enable the system service:

```bash
sudo install -o root -g root -m 0755 \
  ~/scripts/teamviewer_session_watchdog.py /usr/local/sbin/teamviewer-session-watchdog
sudo install -o root -g root -m 0644 \
  ~/scripts/systemd/system/teamviewer-session-watchdog.service \
  /etc/systemd/system/teamviewer-session-watchdog.service
sudo systemctl daemon-reload
sudo systemctl enable --now teamviewer-session-watchdog.service
```

Inspect its state and follow recovery events:

```bash
systemctl status teamviewer-session-watchdog.service
journalctl -u teamviewer-session-watchdog.service -f
```

After changing the repository copy, reinstall it and restart only the watchdog:

```bash
sudo install -o root -g root -m 0755 \
  ~/scripts/teamviewer_session_watchdog.py /usr/local/sbin/teamviewer-session-watchdog
sudo systemctl restart teamviewer-session-watchdog.service
```

To remove it:

```bash
sudo systemctl disable --now teamviewer-session-watchdog.service
sudo rm /etc/systemd/system/teamviewer-session-watchdog.service
sudo rm /usr/local/sbin/teamviewer-session-watchdog
sudo systemctl daemon-reload
```


#### Restart TeamViewer daily

Independently of the watchdog, root's crontab restarts `teamviewerd.service` every day at 05:00.
Add this entry with `sudo crontab -e -u root`:

```sh
# Reinicia o TeamViewer diariamente às 05:00
0 5 * * * /usr/bin/systemctl restart teamviewerd.service
```

Check the installed entry and its past runs:

```bash
sudo crontab -l -u root
journalctl -u cron.service --since "-3 days" | grep teamviewerd
```

To change the time or remove the restart, edit or delete that line with `sudo crontab -e -u root`.


### Fix networking not connecting (after coming out from system sleep)

```
sudo su
history
grep 'enp1s0' /var/log/syslog
/etc/init.d/network restart
systemctl status networking.service
systemctl restart NetworkManager

ip addr flush dev wlo1
ip addr flush dev enp1s0
ifdown enp1s0
ifdown wlo1
ifup enp1s0
ifup wlo1
ip a s

# Ensure that /etc/network/interfaces contains the following settings, then run ifdown/ifup
# Verify the connection with `ping 8.8.8.8` or `ping 1.1.1.1`
auto lo
iface lo inet loopback

#auto enp1s0
allow-hotplug enp1s0
iface enp1s0 inet dhcp

auto wlo1
allow-hotplug wlo1
iface wlo1 inet dhcp
```
1. https://routerctrl.com/ubuntu-wi-fi-connected-but-no-internet-access/
1. https://askubuntu.com/questions/293827/error-rtnetlink-answers-file-exists
1. https://raspberrypi.stackexchange.com/questions/13895/solving-rtnetlink-answers-file-exists-when-running-ifup
1. https://unix.stackexchange.com/questions/100588/using-ip-addr-instead-of-ifconfig-reports-rtnetlink-answers-file-exists-on-de

If commands like `docker run -it debian:11 apt update` cannot connect to internet:
```
sudo su
ip link delete docker0
service docker restart
```
1. https://github.com/docker/for-linux/issues/312 - Accidently deleted docker0 bridge. How do i get docker running again?
1. https://forums.docker.com/t/network-bridge-docker0-cant-connect-to-local-network/78175
1. https://stackoverflow.com/questions/58641541/why-docker0-bridge-is-showing-down-in-a-kubernetes-cluster-with-flannel


### Install remmina from snap

1. `sudo snap install remmina`
1. Disable snap auto updates:
   1. https://askubuntu.com/questions/930593/how-to-disable-autorefresh-in-snap
   1. `sudo snap set system refresh.hold="$(date --date='today+300000 days' --iso-8601=seconds)"`
   1. `sudo snap set system refresh.metered=hold`
   1. `sudo systemctl disable snapd.service`
   1. `sudo vim /etc/hosts` (add `127.0.0.1 api.snapcraft.io`)
1. https://askubuntu.com/questions/1227585/remmina-not-receiving-audio

Run the script `~/scripts/create-remmina-desktops.sh` to create `.desktop` icons from saved Remmina connections and
edit `~/.config/menus/xfce-applications.menu` with the results.
1. `sudo chmod ugo+rwx "$HOME/snap/remmina/" -R`


### Install wine & others

1. Software Manager -> Twinkle -> Install
1. https://www.virtualbox.org/wiki/Linux_Downloads
1. http://wiki.octave.org/Octave_for_Debian_systems
1. https://wiki.winehq.org/Ubuntu
1. https://www.cockos.com/licecap/
1. https://github.com/balena-io/etcher
1. https://askubuntu.com/questions/785657/i-cant-install-gnome-schedule-on-ubuntu-16-04
1. https://askubuntu.com/questions/779946/how-do-i-install-lastfm-scrobblernewbie-at-ubuntu-stuff
1. http://www.aimp2.us/aimp3-download.php (install inside wine)
1. https://www.last.fm/about/trackmymusic?platform=windows (install inside wine)
1. https://askubuntu.com/questions/138908/how-to-execute-a-script-just-by-double-clicking-like-exe-files-in-windows
1. Wireshark
   * https://askubuntu.com/questions/700712/how-to-install-wireshark
   * https://askubuntu.com/questions/74059/how-do-i-run-wireshark-with-root-privileges
1. https://www.syntevo.com/smartgit/download/
   Sometimes ignored directories are containing tracked files in which case changes to these files might not show up automatically. If this is the case for you, you may disable this optimization by setting system property 'fileMonitor.excludeIgnoredDirectories=false'.


### Configure Second Monitor

1. https://www.ostechnix.com/how-to-adjust-monitor-brightness-from-command-line-in-linux/
   ```
   $ xrandr -q
   HDMI-1 connected primary 1920x1080+0+0 (normal left inverted right x axis y axis) 510mm x 290mm
   DP-1 connected 1920x1080+1920+0 (normal left inverted right x axis y axis) 510mm x 290mm
   $ xrandr --output DP-1 --brightness 0.7
   $ xrandr --output DP-1 --gamma 0.9:0.9:0.9
   ```

1. https://github.com/calandoa/movescreen
   ```
   ./movescreen.py right
   ./movescreen.py left
   ```

1. To see all current monitor settings
   * http://shallowsky.com/blog/tags/x11/
   ```
   $ xrandr --verbose
   ```

1. How do I save my new resolution setting with xrandr?
   * Create the `$HOME/.xprofile` and set it as executable `chmod +x "$HOME/.xprofile"`:
   ```sh
   #!/bin/bash
   xrandr --output DP-1 --brightness 1.0
   xrandr --output DP-1 --gamma 0.85:0.85:0.85
   ```
   * https://askubuntu.com/questions/754231/how-do-i-save-my-new-resolution-setting-with-xrandr
   * https://wiki.archlinux.org/index.php/Xprofile

My old settings:
```
xrandr --output eDP-1 --brightness 0.6
xrandr --output eDP-1 --gamma 0.85:0.85:0.85

xrandr --output eDP-1 --brightness 0.9
xrandr --output eDP-1 --gamma 0.65:0.65:0.65
```

### Disable line wrap

1. `setterm -linewrap off`
1. https://unix.stackexchange.com/questions/20493/how-to-disable-line-wrap-in-a-terminal/345492


### Tilix settings

Save current settings to file:
```bash
dconf dump /com/gexperts/Tilix/ > ~/scripts/tilix-backup.dconf
```

Restore settings from file:
```bash
dconf load /com/gexperts/Tilix/ < ~/scripts/tilix-backup.dconf
```


### Remove Default XFCE 4 Keybinds

1. All Settings -> Window Manger -> Keyboard ->
   * Raise Window, `Alt+Shift+PgUp`
   * Lower Window, `Alt+Shift+PgDown`


### Create Default Keybinds

1. `Ctrl+Alt+J`, subl -n
1. `Ctrl+Alt+O`, gnome-calculator
1. `Ctrl+Alt+H`, gnome-system-monitor
1. `Ctrl+Print`, flameshot gui
1. [.local/bin/play_stop_music.sh](.local/bin/play_stop_music.sh)
   1. `Pause`, play_stop_music.sh space
   1. `Alt+Super+Up`, play_stop_music.sh Up
   1. `Alt+Super+Down`, play_stop_music.sh Down
   1. `Alt+Super+Left`, play_stop_music.sh F1
   1. `Alt+Super+Right`, play_stop_music.sh F2
1. `Alt+Super+0`, wmctrl -x -a aimp.exe.Wine
1. `Alt+Super+1`, wmctrl -x -a minilyrics.exe.Wine
   * To list active windows use `wmctrl -lx`

**`/home/evandro/.local/share/applications/lastfm.desktop`**
```
[Desktop Entry]
Version=1.1
Type=Application
Name=Last.fm
Comment=Listen to Last.fm radio
Icon=lastfm
Exec=wine "/home/evandro/.wine/dosdevices/c:/Program Files (x86)/Last.fm/Last.fm Scrobbler.exe"
Actions=
Categories=Audio;AudioVideo;Qt;
StartupNotify=true
```

**`/home/evandro/.local/share/applications/menulibre-aimp3.desktop`**
```
[Desktop Entry]
Version=1.1
Type=Application
Name=AIMP3
Comment=Music Player running on Wine
Icon=applications-other
Exec=wine "/home/evandro/Programs/AIMP3/AIMP.exe"
Actions=
Categories=AudioVideo;
```

**`/home/evandro/.local/share/applications/menulibre-minilyrics-wine.desktop`**
```
[Desktop Entry]
Version=1.1
Type=Application
Name=Minilyrics Wine
Comment=A small descriptive blurb about this application.
Icon=applications-other
Exec=wine "/home/evandro/.wine/dosdevices/c:/Program Files (x86)/MiniLyrics/MiniLyrics.exe"
Actions=
Categories=AudioVideo;
```


### Linux system information

1. **`lshw -class disk`**
    ```
      *-disk:0
           description: ATA Disk
           product: WDC WD20EFRX-68E
           vendor: Western Digital
           physical id: 0
           bus info: scsi@0:0.0.0
           logical name: /dev/sda
           version: 82.0
           serial: WD-WCC4M0NJKLUP
           size: 1863GiB (2TB)
           capabilities: gpt-1.00 partitioned partitioned:gpt
           configuration: ansiversion=5 guid=3fc710f6-7e35-4a0a-9142-73a813966c3b
    ```

1. **`sudo smartctl --all /dev/nvme0n1`**
    ```
      smartctl 7.1 2019-12-30 r5022 [x86_64-linux-5.4.0-47-generic] (local build)
      Copyright (C) 2002-19, Bruce Allen, Christian Franke, www.smartmontools.org

      === START OF INFORMATION SECTION ===
      Model Number:                       CL1-3D256-Q11 NVMe SSSTC 256GB
      Serial Number:                      TW0TN2CC9DH0003I05HD
      Firmware Version:                   22301115
      PCI Vendor ID:                      0x1e95
      PCI Vendor Subsystem ID:            0x126f
      IEEE OUI Identifier:                0x38f601
      Total NVM Capacity:                 256.060.514.304 [256 GB]
      Unallocated NVM Capacity:           0
      Controller ID:                      1
      Number of Namespaces:               1
      Namespace 1 Size/Capacity:          256.060.514.304 [256 GB]
      Namespace 1 Formatted LBA Size:     512
      Namespace 1 IEEE EUI-64:            002303 56303ac67b
      Local Time is:                      Thu Feb 18 09:46:11 2021 -03
      Firmware Updates (0x14):            2 Slots, no Reset required
      Optional Admin Commands (0x0017):   Security Format Frmw_DL Self_Test
      Optional NVM Commands (0x001f):     Comp Wr_Unc DS_Mngmt Wr_Zero Sav/Sel_Feat
      Maximum Data Transfer Size:         32 Pages
      Warning  Comp. Temp. Threshold:     83 Celsius
      Critical Comp. Temp. Threshold:     85 Celsius

      Supported Power States
      St Op     Max   Active     Idle   RL RT WL WT  Ent_Lat  Ex_Lat
       0 +     3.50W       -        -    0  0  0  0        0       0
       1 +     2.10W       -        -    1  1  1  1        0       0
       2 +     1.65W       -        -    2  2  2  2        0       0
       3 -   0.0500W       -        -    3  3  3  3     5000    5000
       4 -   0.0050W       -        -    4  4  4  4     5000   20000

       Supported LBA Sizes (NSID 0x1)
       Id Fmt  Data  Metadt  Rel_Perf
        0 +     512       0         0

       === START OF SMART DATA SECTION ===
       SMART overall-health self-assessment test result: PASSED

       SMART/Health Information (NVMe Log 0x02)
       Critical Warning:                   0x00
       Temperature:                        33 Celsius
       Available Spare:                    100%
       Available Spare Threshold:          50%
       Percentage Used:                    5%
       Data Units Read:                    9.964.234 [5,10 TB]
       Data Units Written:                 8.399.441 [4,30 TB]
       Host Read Commands:                 376.884.149
       Host Write Commands:                364.516.648
       Controller Busy Time:               12.058
       Power Cycles:                       312
       Power On Hours:                     1.492
       Unsafe Shutdowns:                   62
       Media and Data Integrity Errors:    0
       Error Information Log Entries:      0
       Warning  Comp. Temperature Time:    0
       Critical Comp. Temperature Time:    0
       Temperature Sensor 1:               33 Celsius

       Error Information (NVMe Log 0x01, max 64 entries)
       No Errors Logged
    ```

1. **`sudo apt-get install inxi dmidecode lshw`**
    ```
    $ sudo lshw -short -C memory
    H/W path       Device     Class          Description
    ====================================================
    /0/0                      memory         64KiB BIOS
    /0/3d                     memory         8GiB System Memory
    /0/3d/0                   memory         8GiB DIMM DDR4 Synchronous 2400 MHz (0,4 ns)
    /0/3d/1                   memory         [empty]
    /0/3d/2                   memory         [empty]
    /0/3d/3                   memory         [empty]
    /0/43                     memory         256KiB L1 cache
    /0/44                     memory         1MiB L2 cache
    /0/45                     memory         6MiB L3 cache
    /0/100/1f.2               memory         Memory controller
    ```

1. **`sudo dmidecode --type 17`**
    ```
    # dmidecode 3.1
    Getting SMBIOS data from sysfs.
    SMBIOS 3.0.0 present.

    Handle 0x003E, DMI type 17, 40 bytes
    Memory Device
      Array Handle: 0x003D
      Error Information Handle: Not Provided
      Total Width: 64 bits
      Data Width: 64 bits
      Size: 8192 MB
      Form Factor: DIMM
      Set: None
      Locator: ChannelA-DIMM0
      Bank Locator: BANK 0
      Type: DDR4
      Type Detail: Synchronous
      Speed: 2400 MT/s
      Manufacturer: 859B
      Serial Number: E1A93CFC
      Asset Tag: 9876543210
      Part Number: BLS8G4D240FSB.16FBD2
      Rank: 2
      Configured Clock Speed: 2400 MT/s
      Minimum Voltage: 1.2 V
      Maximum Voltage: 1.2 V
      Configured Voltage: 1.2 V
    ```

1. **`sudo inxi -Fxz`**
    ```
    System:    Host: evandro-pc Kernel: 4.15.0-45-generic x86_64 bits: 64 compiler: gcc v: 7.3.0 Desktop: Xfce 4.12.3
               Distro: Linux Mint 19.1 Tessa base: Ubuntu 18.04 bionic
    Machine:   Type: Desktop System: Gigabyte product: H110M-S2PH v: N/A serial: <filter>
               Mobo: Gigabyte model: H110M-S2PH-CF v: x.x serial: <filter> UEFI: American Megatrends v: F21 date: 06/09/2017
    CPU:       Topology: Quad Core model: Intel Core i5-7400 bits: 64 type: MCP arch: Kaby Lake rev: 9 L2 cache: 6144 KiB
               flags: lm nx pae sse sse2 sse3 sse4_1 sse4_2 ssse3 vmx bogomips: 24000
               Speed: 800 MHz min/max: 800/3500 MHz Core speeds (MHz): 1: 800 2: 800 3: 800 4: 800
    Graphics:  Device-1: Intel HD Graphics 630 vendor: Gigabyte driver: i915 v: kernel bus ID: 00:02.0
               Display: x11 server: X.Org 1.19.6 driver: modesetting unloaded: fbdev,vesa resolution: 1920x1080~60Hz
               OpenGL: renderer: Mesa DRI Intel HD Graphics 630 (Kaby Lake GT2) v: 4.5 Mesa 18.2.2 direct render: Yes
    Audio:     Device-1: Intel 100 Series/C230 Series Family HD Audio vendor: Gigabyte Sunrise Point-H driver: snd_hda_intel
               v: kernel bus ID: 00:1f.3
               Sound Server: ALSA v: k4.15.0-45-generic
    Network:   Device-1: Realtek RTL8111/8168/8411 PCI Express Gigabit Ethernet vendor: Gigabyte driver: r8169 v: 2.3LK-NAPI
               port: e000 bus ID: 01:00.0
               IF: enp1s0 state: up speed: 1000 Mbps duplex: full mac: <filter>
    Drives:    Local Storage: total: 931.51 GiB used: 47.82 GiB (5.1%)
               ID-1: /dev/sda vendor: Western Digital model: WD10EZEX-00WN4A0 size: 931.51 GiB
    Partition: ID-1: / size: 907.63 GiB used: 47.81 GiB (5.3%) fs: ext4 dev: /dev/dm-0
    Sensors:   System Temperatures: cpu: 29.8 C mobo: 27.8 C
               Fan Speeds (RPM): N/A
    Info:      Processes: 236 Uptime: 1h 13m Memory: 7.68 GiB used: 4.39 GiB (57.2%) Init: systemd runlevel: 5 Compilers:
               gcc: 7.3.0 Shell: bash v: 4.4.19 inxi: 3.0.27
    ```

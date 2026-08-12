#!/bin/sh
set -u

stamp=$(date +%Y%m%d-%H%M%S)
out="bc250-beta51-$stamp"
mkdir -p "$out/acpi" "$out/sysfs"

capture() {
    name=$1
    shift
    "$@" >"$out/$name.txt" 2>&1 || true
}

capture uname uname -a
capture cmdline sh -c 'cat /proc/cmdline'
capture cpuinfo sh -c 'cat /proc/cpuinfo'
capture meminfo sh -c 'cat /proc/meminfo'
capture iomem sh -c 'cat /proc/iomem'
capture interrupts sh -c 'cat /proc/interrupts'
capture lscpu lscpu
capture lspci-nnvv lspci -nnvv
capture lsmod lsmod
capture dmesg dmesg
capture sensors sensors
capture cpupower-idle cpupower idle-info
capture cpupower-frequency cpupower frequency-info
capture turbostat turbostat --quiet --show Busy%,Bzy_MHz,TSC_MHz,IRQ,POLL,C1,C2,C3,PkgWatt,CorWatt,GFXWatt,RAMWatt -i 1 -n 10
capture rocminfo rocminfo
capture clinfo clinfo
capture vainfo vainfo
capture vulkaninfo-summary vulkaninfo --summary

if command -v acpidump >/dev/null 2>&1; then
    acpidump -b -z -o "$out/acpi/tables.dat" >"$out/acpidump.log" 2>&1 || true
    acpidump >"$out/acpi/acpidump.txt" 2>"$out/acpidump-text.log" || true
fi

if command -v iasl >/dev/null 2>&1 && [ -f "$out/acpi/acpidump.txt" ]; then
    (cd "$out/acpi" && iasl -d acpidump.txt) >"$out/iasl.log" 2>&1 || true
fi

for path in \
    /sys/devices/system/cpu/cpufreq/boost \
    /sys/devices/system/cpu/cpuidle/current_driver \
    /sys/devices/system/cpu/cpuidle/current_governor_ro \
    /sys/module/amd_iommu/parameters/* \
    /sys/module/amdgpu/parameters/* \
    /sys/kernel/iommu_groups/*/devices/* \
    /sys/class/drm/card*/device/mem_info_* \
    /sys/class/drm/card*/device/power_dpm_* \
    /sys/class/drm/card*/device/pp_dpm_* \
    /sys/class/drm/card*/device/gpu_busy_percent \
    /sys/class/drm/card*/device/gpu_metrics \
    /sys/class/hwmon/hwmon*/name \
    /sys/class/hwmon/hwmon*/temp*_input \
    /sys/class/hwmon/hwmon*/power*_input \
    /sys/class/hwmon/hwmon*/power*_average \
    /sys/class/hwmon/hwmon*/in*_input; do
    [ -e "$path" ] || continue
    safe=$(printf '%s' "$path" | sed 's#^/##; s#/#__#g')
    if [ -r "$path" ]; then
        cat "$path" >"$out/sysfs/$safe" 2>/dev/null || true
    else
        printf 'not readable\n' >"$out/sysfs/$safe"
    fi
done

if [ -d /sys/kernel/debug/dri ]; then
    for path in /sys/kernel/debug/dri/*/amdgpu_gfxoff*; do
        [ -e "$path" ] || continue
        safe=$(printf '%s' "$path" | sed 's#^/##; s#/#__#g')
        xxd "$path" >"$out/sysfs/$safe" 2>/dev/null || true
    done
fi

capture journal-kernel journalctl -b -k --no-pager
capture packages sh -c 'command -v rpm >/dev/null && rpm -qa || command -v dpkg-query >/dev/null && dpkg-query -W'

printf '%s\n' \
    "BC250 Beta 5.1 collection" \
    "Record BIOS build, CPU mask, ACPI-injection state, core-unlock state," \
    "UMA selection, IOMMU, Above 4G and wall-power measurement manually." \
    >"$out/TEST-CONTEXT.txt"

tar -czf "$out.tar.gz" "$out"
printf 'Created %s.tar.gz\n' "$out"

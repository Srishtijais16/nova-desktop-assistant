"""
System utilities service for system information and control
"""
import os
import sys
import subprocess
import platform
from datetime import datetime
from typing import Dict, Any
from pathlib import Path
import psutil
from backend.utils.logger import log


class SystemService:
    """Service for system utilities and information"""

    def __init__(self):
        """Initialize system service"""
        self._platform = platform.system()  # "Linux", "Windows", "Darwin"
        log.info(f"System service initialized (platform={self._platform})")

    async def execute(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        try:
            if action == "get_time":
                return await self.get_time()
            elif action == "get_battery":
                return await self.get_battery()
            elif action == "get_system_stats":
                return await self.get_system_stats()
            elif action == "take_screenshot":
                return await self.take_screenshot()
            elif action == "set_volume":
                return await self.set_volume(parameters.get('level', 50))
            elif action == "adjust_volume":
                return await self.adjust_volume(parameters.get('direction', 'up'))
            else:
                return {"success": False, "message": f"Unknown action: {action}"}
        except Exception as e:
            log.error(f"Error executing system action {action}: {str(e)}")
            return {"success": False, "message": str(e)}

    async def get_time(self) -> Dict[str, Any]:
        try:
            now = datetime.now()
            time_info = {
                'time': now.strftime('%I:%M %p'),
                'date': now.strftime('%A, %B %d, %Y'),
                'timestamp': now.isoformat()
            }
            return {
                "success": True,
                "message": f"It's {time_info['time']} on {time_info['date']}",
                "data": time_info
            }
        except Exception as e:
            log.error(f"Error getting time: {str(e)}")
            return {"success": False, "message": f"Failed to get time: {str(e)}"}

    async def get_battery(self) -> Dict[str, Any]:
        try:
            battery = psutil.sensors_battery()
            if battery is None:
                return {"success": False, "message": "No battery found (desktop system?)"}

            battery_info = {
                'percent': battery.percent,
                'plugged': battery.power_plugged,
                'time_left': battery.secsleft if battery.secsleft not in (
                    psutil.POWER_TIME_UNLIMITED, psutil.POWER_TIME_UNKNOWN
                ) else None
            }

            status = "charging" if battery.power_plugged else "discharging"
            message = f"Battery is at {battery.percent}% ({status})"

            if battery_info['time_left'] and battery_info['time_left'] > 0:
                hours = battery_info['time_left'] // 3600
                minutes = (battery_info['time_left'] % 3600) // 60
                message += f", {hours}h {minutes}m remaining"

            return {"success": True, "message": message, "data": battery_info}
        except Exception as e:
            log.error(f"Error getting battery info: {str(e)}")
            return {"success": False, "message": f"Failed to get battery info: {str(e)}"}

    async def get_system_stats(self) -> Dict[str, Any]:
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()

            # Cross-platform: use home drive on Windows, / on Unix
            disk_path = os.environ.get("SYSTEMDRIVE", "C:\\") if self._platform == "Windows" else "/"
            disk = psutil.disk_usage(disk_path)

            stats = {
                'cpu_percent': cpu_percent,
                'memory_percent': memory.percent,
                'memory_used_gb': round(memory.used / (1024**3), 2),
                'memory_total_gb': round(memory.total / (1024**3), 2),
                'disk_percent': disk.percent,
                'disk_used_gb': round(disk.used / (1024**3), 2),
                'disk_total_gb': round(disk.total / (1024**3), 2)
            }

            message = (
                f"CPU: {cpu_percent}%, RAM: {memory.percent}% "
                f"({stats['memory_used_gb']}/{stats['memory_total_gb']} GB)"
            )
            return {"success": True, "message": message, "data": stats}
        except Exception as e:
            log.error(f"Error getting system stats: {str(e)}")
            return {"success": False, "message": f"Failed to get system stats: {str(e)}"}

    async def take_screenshot(self) -> Dict[str, Any]:
        try:
            # Cross-platform screenshots directory
            if self._platform == "Windows":
                screenshots_dir = Path.home() / "Pictures" / "Jarvis_Screenshots"
            elif self._platform == "Darwin":
                screenshots_dir = Path.home() / "Pictures" / "Jarvis_Screenshots"
            else:
                # Linux: XDG_PICTURES_DIR or fallback
                screenshots_dir = Path.home() / "Pictures" / "Jarvis_Screenshots"

            screenshots_dir.mkdir(parents=True, exist_ok=True)

            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"screenshot_{timestamp}.png"
            filepath = screenshots_dir / filename

            # Cross-platform screenshot capture
            if self._platform == "Linux":
                # Try multiple tools in order of preference
                taken = False
                for cmd in [
                    ["gnome-screenshot", "-f", str(filepath)],
                    ["scrot", str(filepath)],
                    ["import", "-window", "root", str(filepath)],  # ImageMagick
                ]:
                    try:
                        subprocess.run(cmd, capture_output=True, check=True, timeout=10)
                        taken = True
                        break
                    except (FileNotFoundError, subprocess.CalledProcessError):
                        continue

                if not taken:
                    # Last resort: PIL (works on X11 only)
                    try:
                        from PIL import ImageGrab
                        screenshot = ImageGrab.grab()
                        screenshot.save(filepath)
                    except Exception:
                        return {
                            "success": False,
                            "message": "No screenshot tool found. Install scrot or gnome-screenshot."
                        }
            else:
                # Windows and macOS — PIL ImageGrab works natively
                from PIL import ImageGrab
                screenshot = ImageGrab.grab()
                screenshot.save(filepath)

            log.info(f"Screenshot saved: {filepath}")
            return {
                "success": True,
                "message": f"Screenshot saved to {filename}",
                "data": {'path': str(filepath), 'filename': filename}
            }
        except ImportError:
            return {"success": False, "message": "Screenshot requires Pillow library"}
        except Exception as e:
            log.error(f"Error taking screenshot: {str(e)}")
            return {"success": False, "message": f"Failed to take screenshot: {str(e)}"}

    # ---- Volume control (cross-platform) ---------------------------------

    def _set_volume_linux(self, level: int):
        """Set volume on Linux using available tools."""
        # Try PulseAudio / PipeWire first (modern Linux)
        for cmd in [
            ["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{level}%"],
            ["amixer", "sset", "Master", f"{level}%"],
        ]:
            try:
                subprocess.run(cmd, capture_output=True, check=True, timeout=5)
                return
            except (FileNotFoundError, subprocess.CalledProcessError):
                continue
        raise RuntimeError("No audio control tool found (install pulseaudio-utils or alsa-utils)")

    def _adjust_volume_linux(self, direction: str):
        """Adjust volume on Linux."""
        change = "+5%" if direction == "up" else "-5%"
        for cmd in [
            ["pactl", "set-sink-volume", "@DEFAULT_SINK@", change],
            ["amixer", "sset", "Master", change],
        ]:
            try:
                subprocess.run(cmd, capture_output=True, check=True, timeout=5)
                return
            except (FileNotFoundError, subprocess.CalledProcessError):
                continue
        raise RuntimeError("No audio control tool found")

    def _set_volume_windows(self, level: int):
        """Set volume on Windows using PowerShell / nircmd."""
        # Try nircmd first (common lightweight tool)
        try:
            # nircmd uses 0-65535 scale
            scaled = int(level / 100 * 65535)
            subprocess.run(["nircmd", "setsysvolume", str(scaled)], capture_output=True, check=True, timeout=5)
            return
        except FileNotFoundError:
            pass

        # Fallback: PowerShell with AudioDeviceCmdlets or simple script
        ps_script = f"""
Add-Type -TypeDefinition @'
using System.Runtime.InteropServices;
[Guid("5CDF2C82-841E-4546-9722-0CF74078229A"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IAudioEndpointVolume {{
    int _0(); int _1(); int _2(); int _3();
    int SetMasterVolumeLevelScalar(float fLevel, System.Guid pguidEventContext);
}}
[Guid("D666063F-1587-4E43-81F1-B948E807363F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IMMDevice {{ int Activate(ref System.Guid id, int dwClsCtx, int pActivationParams, out IAudioEndpointVolume ppInterface); }}
[Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IMMDeviceEnumerator {{ int GetDefaultAudioEndpoint(int dataFlow, int role, out IMMDevice ppDevice); }}
[ComImport, Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")] class MMDeviceEnumerator {{}}
'@
$devEnum = New-Object MMDeviceEnumerator
$device = $null
$devEnum.GetDefaultAudioEndpoint(0, 1, [ref]$device)
$guid = [Guid]"5CDF2C82-841E-4546-9722-0CF74078229A"
$vol = $null
$device.Activate([ref]$guid, 1, 0, [ref]$vol)
$vol.SetMasterVolumeLevelScalar({level / 100}, [Guid]::Empty)
"""
        try:
            subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_script],
                capture_output=True, check=True, timeout=10
            )
        except Exception as e:
            raise RuntimeError(f"Failed to set volume on Windows: {e}")

    def _set_volume_darwin(self, level: int):
        """Set volume on macOS."""
        # macOS: 0-7 scale; translate 0-100 → 0-7
        macos_vol = round(level / 100 * 7)
        subprocess.run(["osascript", "-e", f"set volume output volume {level}"],
                       capture_output=True, check=True, timeout=5)

    async def set_volume(self, level: int) -> Dict[str, Any]:
        try:
            level = max(0, min(100, int(level)))

            if self._platform == "Linux":
                self._set_volume_linux(level)
            elif self._platform == "Windows":
                self._set_volume_windows(level)
            elif self._platform == "Darwin":
                self._set_volume_darwin(level)
            else:
                return {"success": False, "message": f"Volume control not supported on {self._platform}"}

            log.info(f"Set volume to {level}%")
            return {"success": True, "message": f"Volume set to {level}%", "data": {'level': level}}
        except Exception as e:
            log.error(f"Error setting volume: {str(e)}")
            return {"success": False, "message": f"Failed to set volume: {str(e)}"}

    async def adjust_volume(self, direction: str) -> Dict[str, Any]:
        try:
            if self._platform == "Linux":
                self._adjust_volume_linux(direction)
            elif self._platform == "Darwin":
                # AppleScript: get current, adjust ±5
                change = 5 if direction == "up" else -5
                script = (
                    f'set curVol to output volume of (get volume settings)\n'
                    f'set volume output volume (curVol + {change})'
                )
                subprocess.run(["osascript", "-e", script], capture_output=True, check=True, timeout=5)
            elif self._platform == "Windows":
                # Use nircmd or PowerShell
                action_cmd = "changesysvolume" if direction == "up" else "changesysvolume"
                delta = "3277" if direction == "up" else "-3277"  # ~5% of 65535
                try:
                    subprocess.run(["nircmd", action_cmd, delta], capture_output=True, check=True, timeout=5)
                except FileNotFoundError:
                    # Fallback: just set to a fixed level
                    return {"success": False, "message": "Install nircmd for volume adjustment on Windows"}
            else:
                return {"success": False, "message": f"Volume control not supported on {self._platform}"}

            action_label = "increased" if direction == "up" else "decreased"
            log.info(f"Volume {action_label}")
            return {"success": True, "message": f"Volume {action_label}", "data": {'direction': direction}}
        except Exception as e:
            log.error(f"Error adjusting volume: {str(e)}")
            return {"success": False, "message": f"Failed to adjust volume: {str(e)}"}

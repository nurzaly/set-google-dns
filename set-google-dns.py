import os
import sys
import ctypes
import platform
import subprocess

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def get_active_interface():
    """Get active network interface on Windows."""
    try:
        result = subprocess.check_output(
            'netsh interface show interface', shell=True, text=True
        )
        for line in result.splitlines():
            if "Connected" in line:
                return line.split()[-1]
    except Exception:
        pass
    return None

def set_dns_google():
    system = platform.system()

    if system == "Windows":
        try:
            interface = get_active_interface()
            if not interface:
                print("❌ No active network interface found.")
                return

            print(f"🔧 Setting Google DNS on: {interface}")
            subprocess.run(
                f'netsh interface ip set dns name="{interface}" static 8.8.8.8',
                shell=True
            )
            subprocess.run(
                f'netsh interface ip add dns name="{interface}" 8.8.4.4 index=2',
                shell=True
            )
            print("✅ DNS set to Google DNS (8.8.8.8, 8.8.4.4)")

        except Exception as e:
            print(f"❌ Error: {e}")

    elif system == "Linux":
        try:
            resolv_conf = "/etc/resolv.conf"
            new_dns = "nameserver 8.8.8.8\nnameserver 8.8.4.4\n"
            with open(resolv_conf, "w") as f:
                f.write(new_dns)
            print("✅ DNS set to Google DNS in /etc/resolv.conf")
        except PermissionError:
            print("❌ Permission denied. Run this script with sudo.")
        except Exception as e:
            print(f"❌ Error: {e}")

    elif system == "Darwin":  # macOS
        try:
            interface = "Wi-Fi"  # change if needed
            subprocess.run(
                ["networksetup", "-setdnsservers", interface, "8.8.8.8", "8.8.4.4"]
            )
            print("✅ DNS set to Google DNS on macOS")
        except Exception as e:
            print(f"❌ Error: {e}")

    else:
        print(f"❌ Unsupported OS: {system}")


def reset_dns():
    system = platform.system()

    if system == "Windows":
        try:
            interface = get_active_interface()
            if not interface:
                print("❌ No active network interface found.")
                return

            print(f"🔧 Resetting DNS to automatic on: {interface}")
            subprocess.run(
                f'netsh interface ip set dns name="{interface}" dhcp',
                shell=True
            )
            print("✅ DNS reset to automatic (via DHCP)")

        except Exception as e:
            print(f"❌ Error: {e}")

    elif system == "Linux":
        try:
            resolv_conf = "/etc/resolv.conf"
            with open(resolv_conf, "w") as f:
                f.write("")
            print("✅ DNS reset (may require restart of NetworkManager)")
        except PermissionError:
            print("❌ Permission denied. Run this script with sudo.")
        except Exception as e:
            print(f"❌ Error: {e}")

    elif system == "Darwin":  # macOS
        try:
            interface = "Wi-Fi"
            subprocess.run(
                ["networksetup", "-setdnsservers", interface, "Empty"]
            )
            print("✅ DNS reset to automatic on macOS")
        except Exception as e:
            print(f"❌ Error: {e}")

    else:
        print(f"❌ Unsupported OS: {system}")


def show_status():
    system = platform.system()

    if system == "Windows":
        try:
            result = subprocess.check_output(
                "netsh interface ip show dns", shell=True, text=True
            )
            print("📡 Current DNS configuration:\n")
            print(result)
        except Exception as e:
            print(f"❌ Error: {e}")

    elif system == "Linux":
        try:
            with open("/etc/resolv.conf", "r") as f:
                content = f.read()
            print("📡 Current DNS configuration (/etc/resolv.conf):\n")
            print(content if content.strip() else "(empty)")
        except Exception as e:
            print(f"❌ Error: {e}")

    elif system == "Darwin":  # macOS
        try:
            result = subprocess.check_output(
                ["scutil", "--dns"], text=True
            )
            print("📡 Current DNS configuration:\n")
            print(result)
        except Exception as e:
            print(f"❌ Error: {e}")

    else:
        print(f"❌ Unsupported OS: {system}")


def main_menu():
    while True:
        print("\n==== DNS Tool ====")
        print("1. Show current DNS")
        print("2. Set Google DNS (8.8.8.8, 8.8.4.4)")
        print("3. Reset DNS to automatic (DHCP)")
        print("0. Exit")

        choice = input("Select an option: ").strip()

        if choice == "1":
            show_status()
        elif choice == "2":
            if platform.system() == "Windows" and not is_admin():
                print("🔒 Relaunching with administrator rights...")
                ctypes.windll.shell32.ShellExecuteW(
                    None, "runas", sys.executable, " ".join(sys.argv), None, 1
                )
                return
            set_dns_google()
        elif choice == "3":
            if platform.system() == "Windows" and not is_admin():
                print("🔒 Relaunching with administrator rights...")
                ctypes.windll.shell32.ShellExecuteW(
                    None, "runas", sys.executable, " ".join(sys.argv), None, 1
                )
                return
            reset_dns()
        elif choice == "0":
            print("👋 Exiting...")
            break
        else:
            print("❌ Invalid option. Please try again.")


if __name__ == "__main__":
    main_menu()
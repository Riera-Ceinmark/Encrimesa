import sys
import subprocess

def edit_network(network_name, ip_address, netmask, gateway=None):
    try:
        # Eliminar cualquier dirección IP existente en la interfaz
        print(f"Flushing existing IP addresses on {network_name}")
        subprocess.run(f"ip addr flush dev {network_name}", shell=True, check=True)

        # Añadir la nueva dirección IP y la máscara de red
        print(f"Setting IP address {ip_address} and netmask {netmask} on {network_name}")
        subprocess.run(f"ip addr add {ip_address}/{netmask} dev {network_name}", shell=True, check=True)

        # Configurar la puerta de enlace si se proporciona
        if gateway:
            print(f"Setting gateway {gateway}")
            subprocess.run(f"ip route add default via {gateway} dev {network_name}", shell=True, check=True)

        # Mostrar la nueva configuración de la interfaz de red
        print(f"New network configuration for {network_name}:")
        subprocess.run(f"ip addr show {network_name}", shell=True)
        subprocess.run(f"ip route show", shell=True)
    except subprocess.CalledProcessError as e:
        print(f"An error occurred while configuring the network interface: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python3 edit_network.py <network_name> <ip_address> <netmask> [gateway]")
        sys.exit(1)

    network_name = sys.argv[1]
    ip_address = sys.argv[2]
    netmask = sys.argv[3]
    gateway = sys.argv[4] if len(sys.argv) > 4 else None

    print(f"Script started with arguments: {network_name}, {ip_address}, {netmask}, {gateway}")
    edit_network(network_name, ip_address, netmask, gateway)

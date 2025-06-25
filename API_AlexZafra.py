
import requests
import sys
import urllib.parse

API_BASE = "https://vpic.nhtsa.dot.gov/api/vehicles"

def main_menu():
    print("=== BUSCADOR DE VEHICULOS ===")

    while True:
        print("\n--- MENU PRINCIPAL ---")
        print("1. Buscar modelos por marca")
        print("2. Ver recomendaciones (marcas populares)")
        print("3. Buscar por popularidad")
        print("4. Salir")
        opcion = input("Selecciona una opcion (1-4): ")

        if opcion == "1":
            seleccionar_marca_por_numero()
        elif opcion == "2":
            mostrar_modelos_de_marcas(["Toyota", "Honda", "Ford"], "RECOMENDACIONES")
        elif opcion == "3":
            mostrar_modelos_de_marcas(["BMW", "Tesla", "Chevrolet"], "MARCAS POPULARES")
        elif opcion == "4":
            print("Hasta luego")
            sys.exit()
        else:
            print("Opcion no valida. Intenta de nuevo.")

# 1: Mostrar lista de marcas con numero para elegir
def seleccionar_marca_por_numero():
    # obtenemos solo marcas de vehiculos tipo 'car'
    url = f"{API_BASE}/GetMakesForVehicleType/car?format=json"
    respuesta = requests.get(url)
    try:
        datos = respuesta.json()
    except ValueError:
        print("Error al obtener las marcas.")
        return

    marcas = datos.get("Results", [])
    if not marcas:
        print("No se encontraron marcas.")
        return

    # mostrar marcas con numero
    print("\nMarcas disponibles (vehiculos tipo coche):")
    for i, marca in enumerate(marcas, start=1):
        print(f"{i}. {marca['MakeName']}")

    while True:
        opcion = input("Selecciona el numero de la marca que quieres buscar o Enter para volver: ").strip()
        if not opcion:
            break
        elif opcion.isdigit() and 1 <= int(opcion) <= len(marcas):
            marca_seleccionada = marcas[int(opcion) - 1]["MakeName"]
            obtener_modelos_y_mostrar(marca_seleccionada)
            break
        else:
            print("Opcion no valida. Introduce un numero de la lista o pulsa Enter para salir.")

# 2 y 3: Mostrar modelos de varias marcas predefinidas
def mostrar_modelos_de_marcas(lista_marcas, titulo):
    print(f"\n--- {titulo.upper()} ---")
    for marca in lista_marcas:
        continuar = obtener_modelos_y_mostrar(marca)
        if continuar:
            input("\nPulsa Enter para continuar con la siguiente marca...")
        else:
            break

def obtener_modelos_y_mostrar(marca):
    marca_codificada = urllib.parse.quote(marca.strip())  # codificar para URL
    url = f"{API_BASE}/GetModelsForMake/{marca_codificada}?format=json"
    respuesta = requests.get(url)

    try:
        datos = respuesta.json()
    except ValueError:
        print(f"Error al procesar los datos de la marca '{marca}'.")
        return True

    if datos["Count"] == 0:
        print(f"No se encontraron modelos para la marca '{marca}'.")
        return True

    modelos = datos["Results"]

    salir = False
    while not salir:
        print(f"\nModelos de {marca}:")
        for i, modelo in enumerate(modelos, start=1):
            print(f"{i}. {modelo['Model_Name']}")

        # menu de acciones
        opcion = input("¿Ver mas info? (numero), VIN (v), Enter para volver: ").strip()
        if not opcion:
            return True
        elif opcion.lower() == "v":
            decodificar_vin()
            salir = True  # Salir despues de mostrar el VIN
        elif opcion.isdigit() and 1 <= int(opcion) <= len(modelos):
            modelo_seleccionado = modelos[int(opcion) - 1]["Model_Name"]
            mostrar_info_modelo(modelo_seleccionado)
            input("\nPulsa Enter para volver a la lista de modelos...")
        else:
            print("Opcion no valida. Introduce un numero, 'v' para VIN o Enter.")


# informacion adicional del modelo seleccionado por el usuario
def mostrar_info_modelo(modelo):
    # Ahora solo muestra info basica ya que no hay datos detallados por modelo en la API
    print(f"\nInformacion basica del modelo '{modelo}':")
    print(f"- Modelo: {modelo}")
    print("- Para informacion detallada, introduce un VIN en la opcion 'v' cuando se solicite.")

# funcion para decodificar un VIN y mostrar informacion util
def decodificar_vin():
    vin = input("Introduce un VIN (Vehicle Identification Number): ").strip()
    vin_codificado = urllib.parse.quote(vin)
    url = f"{API_BASE}/DecodeVin/{vin_codificado}?format=json"
    respuesta = requests.get(url)
    datos = respuesta.json()

    if datos["Count"] == 0 or not datos["Results"]:
        print(f"No se encontro informacion para el VIN '{vin}'.")
        return

    print(f"\nInformacion decodificada para el VIN '{vin}':")
    for item in datos["Results"]:
        valor = item.get("Value")
        nombre = item.get("Variable")
        if valor and valor != "Not Applicable" and valor != "0":
            print(f"- {nombre}: {valor}")

if __name__ == "__main__":
    main_menu()


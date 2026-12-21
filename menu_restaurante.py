"""Sistema interactivo de menú y pedidos para un restaurante."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Platillo:
    codigo: str
    nombre: str
    categoria: str
    precio: float
    descripcion: str


MENU: list[Platillo] = [
    # Entradas
    Platillo("E1", "Guacamole con totopos", "Entradas", 85.00, "Aguacate fresco, pico de gallo y limón"),
    Platillo("E2", "Sopa de tortilla", "Entradas", 95.00, "Caldo de jitomate, tiras crujientes, queso y aguacate"),
    Platillo("E3", "Queso fundido con chorizo", "Entradas", 115.00, "Servido con tortillas de harina recién hechas"),
    # Platos Fuertes
    Platillo("P1", "Tacos al pastor (4 pzas)", "Platos Fuertes", 130.00, "Con piña asada, cilantro, cebolla y salsa de la casa"),
    Platillo("P2", "Arrachera a la parrilla", "Platos Fuertes", 245.00, "250 g con papas gajo, nopales y cebollitas cambray"),
    Platillo("P3", "Enchiladas suizas", "Platos Fuertes", 165.00, "Rellenas de pollo en salsa verde cremosa y queso gratinado"),
    Platillo("P4", "Salmón a las finas hierbas", "Platos Fuertes", 260.00, "Acompañado de puré de papa y vegetales salteados"),
    # Bebidas
    Platillo("B1", "Agua fresca del día", "Bebidas", 45.00, "Jamaica, horchata o limón con chía (500 ml)"),
    Platillo("B2", "Refresco", "Bebidas", 40.00, "Variedad de sabores (355 ml)"),
    Platillo("B3", "Limonada mineral", "Bebidas", 55.00, "Preparada al momento con jugo natural"),
    Platillo("B4", "Café americano", "Bebidas", 45.00, "Grano recién molido"),
    # Postres
    Platillo("D1", "Flan napolitano", "Postres", 75.00, "Con caramelo casero"),
    Platillo("D2", "Pastel de tres leches", "Postres", 85.00, "Bizcocho suave con crema batida y canela"),
    Platillo("D3", "Churros con chocolate (4 pzas)", "Postres", 80.00, "Espolvoreados con azúcar y canela"),
]

PLATILLOS_POR_CODIGO: dict[str, Platillo] = {p.codigo: p for p in MENU}
CATEGORIAS: list[str] = ["Entradas", "Platos Fuertes", "Bebidas", "Postres"]
IVA = 0.16


def mostrar_encabezado(titulo: str) -> None:
    ancho = 68
    print("\n" + "=" * ancho)
    print(titulo.center(ancho))
    print("=" * ancho)


def mostrar_menu(categoria_filtro: str | None = None) -> None:
    titulo = f"MENÚ - {categoria_filtro.upper()}" if categoria_filtro else "MENÚ DEL RESTAURANTE 'LA BUENA MESA'"
    mostrar_encabezado(titulo)

    categorias = [categoria_filtro] if categoria_filtro else CATEGORIAS
    for categoria in categorias:
        print(f"\n--- {categoria.upper()} ---")
        for p in MENU:
            if p.categoria == categoria:
                print(f"  [{p.codigo}] {p.nombre:<32} ${p.precio:>7.2f}")
                print(f"       {p.descripcion}")
    print()


def agregar_al_pedido(pedido: dict[str, int]) -> None:
    mostrar_menu()
    codigo = input("Ingresa el código del platillo (ej. P1) o Enter para cancelar: ").strip().upper()
    if not codigo:
        return

    if codigo not in PLATILLOS_POR_CODIGO:
        print(f"Código '{codigo}' no encontrado. Intenta de nuevo.")
        return

    cantidad_txt = input("Cantidad: ").strip()
    if not cantidad_txt.isdigit() or int(cantidad_txt) <= 0:
        print("Cantidad inválida. Debe ser un número entero mayor a 0.")
        return

    cantidad = int(cantidad_txt)
    pedido[codigo] = pedido.get(codigo, 0) + cantidad
    platillo = PLATILLOS_POR_CODIGO[codigo]
    print(f"Agregado: {cantidad} x {platillo.nombre} (${platillo.precio * cantidad:.2f})")


def mostrar_pedido(pedido: dict[str, int]) -> None:
    mostrar_encabezado("TU PEDIDO ACTUAL")
    if not pedido:
        print("Tu pedido está vacío.")
        return

    subtotal = 0.0
    for codigo, cantidad in pedido.items():
        p = PLATILLOS_POR_CODIGO[codigo]
        importe = p.precio * cantidad
        subtotal += importe
        print(f"  [{codigo}] {cantidad:>2} x {p.nombre:<30} ${importe:>8.2f}")

    print("-" * 68)
    print(f"  {'Subtotal:':<40} ${subtotal:>8.2f}")


def quitar_del_pedido(pedido: dict[str, int]) -> None:
    if not pedido:
        print("\nTu pedido está vacío.")
        return

    mostrar_pedido(pedido)
    codigo = input("\nIngresa el código del platillo a quitar (o Enter para cancelar): ").strip().upper()
    if not codigo:
        return

    if codigo not in pedido:
        print(f"El platillo '{codigo}' no está en tu pedido.")
        return

    cantidad_txt = input(f"¿Cuántos deseas quitar? (actual: {pedido[codigo]}, Enter para quitar todos): ").strip()
    if not cantidad_txt:
        eliminado = PLATILLOS_POR_CODIGO[codigo].nombre
        del pedido[codigo]
        print(f"Se quitó '{eliminado}' del pedido.")
        return

    if not cantidad_txt.isdigit() or int(cantidad_txt) <= 0:
        print("Cantidad inválida.")
        return

    quitar = int(cantidad_txt)
    if quitar >= pedido[codigo]:
        del pedido[codigo]
    else:
        pedido[codigo] -= quitar
    print("Pedido actualizado.")


def finalizar_pedido(pedido: dict[str, int]) -> bool:
    if not pedido:
        print("\nNo hay platillos en tu pedido para finalizar.")
        return False

    propina_txt = input("\n¿Deseas agregar propina? Ingresa porcentaje (ej. 10, 15) o 0: ").strip()
    if not propina_txt:
        propina_pct = 0.0
    else:
        try:
            propina_pct = float(propina_txt)
            if propina_pct < 0:
                propina_pct = 0.0
        except ValueError:
            print("Porcentaje inválido; se aplicará 0% de propina.")
            propina_pct = 0.0

    mostrar_encabezado("TICKET DE COMPRA - LA BUENA MESA")
    subtotal = 0.0
    for codigo, cantidad in pedido.items():
        p = PLATILLOS_POR_CODIGO[codigo]
        importe = p.precio * cantidad
        subtotal += importe
        print(f"  {cantidad:>2} x {p.nombre:<35} ${importe:>8.2f}")

    impuesto = subtotal * IVA
    propina = subtotal * (propina_pct / 100.0)
    total = subtotal + impuesto + propina

    print("-" * 68)
    print(f"  {'Subtotal:':<40} ${subtotal:>8.2f}")
    print(f"  {f'IVA ({int(IVA * 100)}%):':<40} ${impuesto:>8.2f}")
    if propina > 0:
        print(f"  {f'Propina ({propina_pct:g}%):':<40} ${propina:>8.2f}")
    print("=" * 68)
    print(f"  {'TOTAL A PAGAR:':<40} ${total:>8.2f}")
    print("=" * 68)
    print("\n¡Gracias por tu pedido! Buen provecho.\n")
    pedido.clear()
    return True


def filtrar_por_categoria() -> None:
    print("\nCategorías disponibles:")
    for idx, cat in enumerate(CATEGORIAS, start=1):
        print(f"  {idx}. {cat}")
    opcion = input("Elige una categoría (número): ").strip()
    if opcion.isdigit() and 1 <= int(opcion) <= len(CATEGORIAS):
        mostrar_menu(CATEGORIAS[int(opcion) - 1])
    else:
        print("Opción no válida.")


def main() -> None:
    pedido: dict[str, int] = {}

    while True:
        mostrar_encabezado("RESTAURANTE 'LA BUENA MESA'")
        print("  1. Ver menú completo")
        print("  2. Ver menú por categoría")
        print("  3. Agregar platillo al pedido")
        print("  4. Ver pedido actual")
        print("  5. Quitar platillo del pedido")
        print("  6. Finalizar pedido y pagar")
        print("  7. Salir")

        opcion = input("\nSelecciona una opción (1-7): ").strip()

        if opcion == "1":
            mostrar_menu()
        elif opcion == "2":
            filtrar_por_categoria()
        elif opcion == "3":
            agregar_al_pedido(pedido)
        elif opcion == "4":
            mostrar_pedido(pedido)
        elif opcion == "5":
            quitar_del_pedido(pedido)
        elif opcion == "6":
            finalizar_pedido(pedido)
        elif opcion == "7":
            print("\n¡Hasta pronto!")
            break
        else:
            print("\nOpción no válida. Por favor elige un número del 1 al 7.")


if __name__ == "__main__":
    main()

"""
Catalog of categories the radar watches. Edit here to tune the radar.

Keywords and titles are pt-BR on purpose: they must match the Brazilian blogs
and are shown to the user. List order defines priority — a promotion goes only
into the first category it matches.
"""
from __future__ import annotations

from domain.value_objects.category import Category

DESTINATIONS = (
    # Chile
    "chile", "santiago", "valparaiso", "vina del mar", "atacama", "punta arenas",
    # Gramado area (nearest airports: POA and CXJ)
    "gramado", "canela", "serra gaucha", "porto alegre", "caxias do sul",
)

LODGING = (
    "hotel", "hoteis", "hospedagem", "pousada", "resort", "diaria", "diarias",
    "airbnb", "booking", "hoteis.com", "accor", "marriott", "hilton", "ihg",
)

CATEGORIES: tuple[Category, ...] = (
    Category(
        key="transfer",
        title="🔁 Transferência bonificada Livelo → LATAM Pass",
        rules=((
            ("livelo",),
            ("latam",),
            ("transferencia", "transferir", "bonus", "bonificada"),
        ),),
        uses_min_bonus=True,
        club_warning=True,
    ),
    Category(
        key="points_purchase",
        title="💰 Compra de pontos/milhas com desconto",
        rules=((
            ("livelo", "latam pass"),
            ("compra de pontos", "comprar pontos", "compre pontos",
             "compra de milhas", "comprar milhas", "compre milhas"),
        ),),
        club_warning=True,
    ),
    Category(
        key="flights",
        title="✈️ Passagens em milhas — Chile e Gramado",
        rules=((
            ("latam",),
            ("milhas", "pontos", "resgate"),
            DESTINATIONS,
        ),),
    ),
    Category(
        key="hotels",
        title="🏨 Hospedagem — destinos e pontos Livelo",
        rules=(
            (LODGING, DESTINATIONS),     # hotel deals at the trip destinations
            (("livelo",), LODGING),      # earning Livelo points on hotel bookings
        ),
    ),
    Category(
        key="shopping",
        title="🛒 Shopping Livelo — lojas e serviços que você usa",
        rules=((
            ("livelo",),
            ("amazon", "mercado livre", "uber", "localiza"),
        ),),
    ),
)

"""
Catalog of categories the radar watches. Edit here to tune the radar.

Keywords and titles are pt-BR on purpose: they must match the Brazilian blogs
and are shown to the user. List order defines priority — a promotion goes only
into the first category it matches.
"""
from __future__ import annotations

from domain.value_objects.category import Category

# Words that show the deal is about issuing a ticket, so card sign-up bonuses
# ("40 mil milhas na adesao do cartao LATAM Pass") don't land in the flights group.
FLIGHT_WORDS = (
    "passagem", "passagens", "voo", "voos", "resgate", "resgates",
    "emita", "emitir", "emissao", "trecho", "trechos", "ida e volta",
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
             "compra de milhas", "comprar milhas", "compre milhas",
             "milheiro", "clube livelo", "clube latam pass"),
        ),),
        club_warning=True,
    ),
    Category(
        key="flights",
        title="✈️ Passagens em milhas LATAM Pass",
        rules=((
            ("latam",),
            ("milhas", "pontos"),
            FLIGHT_WORDS,
        ),),
    ),
    Category(
        key="earn_latam_pass",
        title="🎁 Ganhar milhas LATAM Pass",
        # Card sign-up bonuses and transfers from other partners (Premmia, banks...).
        # Livelo -> LATAM Pass transfers are caught first by "transfer", which keeps
        # the minimum bonus rule; that rule does not apply to other partners.
        rules=((
            ("latam pass",),
            ("ganhe", "receba", "acumule", "acumular", "bonus", "bonificada",
             "adesao", "transferencia", "transferir"),
        ),),
    ),
    Category(
        key="hotels",
        title="🏨 Hospedagem que dá pontos Livelo",
        rules=((
            ("livelo",),
            LODGING,
        ),),
    ),
    Category(
        key="shopping",
        title="🛒 Shopping Livelo — lojas e serviços que você usa",
        rules=((
            ("livelo",),
            ("amazon", "mercado livre", "uber", "localiza"),
        ),),
    ),
    Category(
        key="earn_livelo",
        title="🎁 Ganhar pontos Livelo — outras promoções",
        # Safety net, kept last: Livelo earning deals not caught by the categories above.
        # Excludes other airline programs, so Livelo -> Smiles/Azul transfers
        # (spending points, not earning) stay out.
        rules=((
            ("livelo",),
            ("ganhe", "ganhar", "receba", "acumule", "acumular", "pontos por real",
             "ponto por real", "pontos em dobro", "pontos extras", "bonus",
             "bonificada", "adesao", "cashback"),
        ),),
        excludes=("smiles", "azul", "tudoazul", "tap", "iberia", "aeromexico",
                  "aadvantage", "flying blue", "copa"),
    ),
)

import logging

from extract import load_csv
from transform import (
    filter_expensive_items,
    join_dataframes,
    calculate_monthly_sales,
)
from validate import (
    check_invalid_prices,
    check_nulls,
    check_orphans,
    check_row_count,
    validate_unique,
)

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(levelname)s - %(message)s")


def main():
    """
    Pipeline d'exploration des données Olist.

    Étapes :
    1. Charger les fichiers CSV.
    2. Vérifier la qualité des données.
    3. Filtrer les articles chers.
    4. Enrichir les articles avec les produits et catégories.
    5. Vérifier que les jointures n'ont pas modifié le nombre de lignes.
    """

    # --------------------------------------------------
    # 1. EXTRACTION : chargement des données sources
    # --------------------------------------------------

    df_orders = load_csv("olist_orders_dataset.csv")
    df_items = load_csv("olist_order_items_dataset.csv")
    df_products = load_csv("olist_products_dataset.csv")
    df_translation = load_csv("product_category_name_translation.csv")

    print("=== DONNÉES CHARGÉES ===")
    print("Commandes :", len(df_orders))
    print("Articles :", len(df_items))
    print("Produits :", len(df_products))

    # --------------------------------------------------
    # 2. VALIDATION : contrôles de qualité des données
    # --------------------------------------------------

    print("\n=== CONTRÔLES QUALITÉ ===")

    # Chaque commande doit posséder un identifiant unique.
    validate_unique(df_orders, ["order_id"], "df_orders")

    # Une commande peut contenir plusieurs articles.
    # la combinaison order_id + order_item_id doit être unique
    validate_unique(df_items, ["order_id", "order_item_id"], "df_items")

    # Chaque produit doit posséder un identifiant unique.
    validate_unique(df_products, ["product_id"], "df_products")

    print("UNICITE METIER OK! ")

    # Vérifier que toutes les commandes ont un identifiant.
    missing_orders = check_nulls(df_orders, "order_id")

    if missing_orders > 0:
        logging.warning(  # noqa: LOG015
            "%s commande(s) sans identifiant", missing_orders
        )
    else:
        logger.info("Toutes les commandes ont un identifiant")

    # Vérifier que chaque article appartient à une commande existante.
    # Chaque article doit appartenir à une commande existante.
    orphan_items = check_orphans(df_items, df_orders, "order_id")
    if orphan_items > 0:
        logger.warning("%s article(s) sans commande correspondante", orphan_items)
    else:
        logger.info("Tous les articles ont une commande correspondante")

    # Un prix d'article doit être strictement positif.
    invalid_prices = check_invalid_prices(df_items, "price")
    if invalid_prices > 0:
        logger.warning("%s article(s) avec un prix invalide", invalid_prices)
    else:
        logger.info("Tous les prix contrôlés sont valides")

    # --------------------------------------------------
    # 3. TRANSFORMATION : filtrage des articles chers
    # --------------------------------------------------

    # Sélectionner les articles dont le prix est >= 1000 R$.
    most_expensive_items = filter_expensive_items(df_items, 1000)

    print("\n=== FILTRAGE ===")
    print("Nombre d'articles chers :", len(most_expensive_items))

    # --------------------------------------------------
    # 4. TRANSFORMATION : enrichissement des données
    # --------------------------------------------------

    # Ajouter les informations produits grâce à product_id.
    # LEFT JOIN : conserver tous les articles sélectionnés.
    expensive_with_products = join_dataframes(
        most_expensive_items,
        df_products,
        "product_id",
    )

    # Ajouter la traduction anglaise des catégories.
    # LEFT JOIN : conserver les articles même sans traduction.
    expensive_with_products_english = join_dataframes(
        expensive_with_products,
        df_translation,
        "product_category_name",
    )

    # --------------------------------------------------
    # 5. VALIDATION : vérification des jointures
    # --------------------------------------------------

    # Une jointure LEFT peut multiplier les lignes
    # si la clé de la table de droite n'est pas unique.
    # Dans notre cas, nous attendons le même nombre de lignes.

    if not check_row_count(most_expensive_items, expensive_with_products):
        raise ValueError("La jointure avec les produits a modifié le nombre de lignes.")

    if not check_row_count(
        expensive_with_products,
        expensive_with_products_english,
    ):
        raise ValueError(
            "La jointure avec les traductions a modifié le nombre de lignes."
        )

    print("\n=== VÉRIFICATION DES JOINTURES ===")
    print("Jointure produits : OK")
    print("Jointure traductions : OK")

    # --------------------------------------------------
    # 6. RÉSULTAT FINAL
    # --------------------------------------------------

    print("\n=== APERÇU DES ARTICLES CHERS ===")

    print(
        expensive_with_products_english[
            ["product_id", "price", "product_category_name_english"]
        ].head(10)
    )

    monthly_sales = calculate_monthly_sales(df_orders, df_items)

    print("\n=== MONTHLY SALES ===")
    print(monthly_sales)
    print(type(monthly_sales))

# Exécuter le pipeline uniquement si ce fichier
# est lancé directement, et non lorsqu'il est importé.
if __name__ == "__main__":
    main()

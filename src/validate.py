#  Contrôles qualité


def check_duplicates(df, columns):
    duplicates = df.duplicated(subset=columns).sum()
    return duplicates

def validate_unique(df, columns, df_name):
    duplicates = check_duplicates(df, columns)

    if duplicates > 0:
        raise ValueError(
            f"{duplicates} doublon(s) détecté(s) dans {df_name} sur {columns}"
        )

def check_nulls(df, column):
    return df[column].isna().sum()


def check_orphans(df, reference_df, column):
    return (~df[column].isin(reference_df[column])).sum()


def check_invalid_prices(df, column):
    return (df[column] <= 0).sum()


def check_row_count(df_before, df_after):
    return len(df_before) == len(df_after)

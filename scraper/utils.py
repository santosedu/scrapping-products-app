import re

def parse_price(price_str: str) -> float:
    """
    Realiza o parse de strings sujas de preço com símbolos monetários e quebras para float nativo.
    Ex: 'R$ 2.450,90' -> 2450.90
    Ex: '2.399,' -> 2399.0
    Ex: '  1.000  ' -> 1000.0
    """
    if not price_str:
        return 0.0
        
    # Identificar formato com virgula no final '2.399,' (Amazon style fractionless)
    if re.search(r',\s*$', price_str):
        price_str = re.sub(r',\s*$', ',00', price_str)
        
    # Remove R$ e espaços
    clean_str = re.sub(r'[^\d.,]', '', price_str)
    
    if not clean_str:
        return 0.0
        
    # Se existe vírgula E ponto ex: 2.450,90
    if ',' in clean_str and '.' in clean_str:
        clean_str = clean_str.replace('.', '').replace(',', '.')
    # Se existe só vírgula ex: 34,90
    elif ',' in clean_str:
        clean_str = clean_str.replace(',', '.')
    # Se existe só ponto mas é milhar (maior que 3 casas apos ponto? ou 2 casas)
    # Ex: 2.399
    elif clean_str.count('.') >= 1:
        # Verificando se é decimal (ex: 2.5) ou milhar (ex: 2.500)
        parts = clean_str.split('.')
        if len(parts[-1]) == 3: # É milhar (2.000)
            clean_str = clean_str.replace('.', '')
        # Se for 2.50, mantém o ponto

    try:
        return float(clean_str)
    except ValueError:
        return 0.0

def build_price_from_parts(whole: str, fraction: str) -> float:
    """
    Constroi o preço a partir de divisões (whole e fraction).
    Útil para Amazon e ML que separam esses dois.
    whole: '2.399'
    fraction: '90'
    return: 2399.90
    """
    if not whole:
        return 0.0
        
    clean_whole = re.sub(r'[^\d]', '', whole)
    clean_fraction = re.sub(r'[^\d]', '', fraction) if fraction else "00"
    
    if not clean_whole:
        return 0.0
        
    final_price_str = f"{clean_whole}.{clean_fraction}"
    try:
        return float(final_price_str)
    except ValueError:
        return 0.0

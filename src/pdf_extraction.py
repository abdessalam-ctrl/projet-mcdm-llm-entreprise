"""
Extraction et Chunking AMÉLIORÉ (Sémantique + Context Header)
Auteur : Toi (tout seul !)
"""

import os
import re
import fitz  # PyMuPDF
import pandas as pd
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter

# --- CONFIGURATION ---
RAW_DATA_DIR = Path("/Users/abdessalamabdessalam/Downloads/gem-data/data/raw")
OUTPUT_DIR = Path("/Users/abdessalamabdessalam/Downloads/gem-data/data/processed")
OUTPUT_FILE = OUTPUT_DIR / "chunks_bruts.csv"

# Paramètres du chunking
CHUNK_SIZE = 1400       # Taille cible en caractères
CHUNK_OVERLAP = 200     # Chevauchement pour ne pas perdre le fil


def extract_text_with_pages(pdf_path: Path) -> list:
    """
    Extrait le texte page par page (pour garder le numéro de page dans le contexte).
    Retourne une liste de tuples (num_page, texte).
    """
    try:
        doc = fitz.open(pdf_path)
        pages = []
        for page_num, page in enumerate(doc, start=1):
            text = page.get_text("text")
            if text.strip():
                pages.append((page_num, text))
        doc.close()
        return pages
    except Exception as e:
        print(f"   ❌ Erreur lecture {pdf_path.name} : {e}")
        return []


def clean_text(text: str) -> str:
    """Nettoyage basique mais qui préserve les paragraphes."""
    # Remplace 3+ sauts de ligne par 2 (préserve les paragraphes)
    text = re.sub(r'\n{3,}', '\n\n', text)
    # Remplace les espaces multiples par un seul
    text = re.sub(r'[ \t]+', ' ', text)
    return text.strip()


def chunk_with_context(pages: list, company_name: str, file_name: str) -> list:
    """
    Découpe le texte en chunks sémantiques et ajoute un header de contexte.
    """
    # Initialisation du splitter sémantique
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        # Ordre de priorité pour couper : paragraphe > phrase > mot
        separators=["\n\n", "\n", ". ", "? ", "! ", " ", ""],
        length_function=len,
    )

    all_chunks = []
    chunk_id = 0

    for page_num, page_text in pages:
        cleaned = clean_text(page_text)

        # Découpage sémantique de la page
        page_chunks = splitter.split_text(cleaned)

        for chunk in page_chunks:
            # --- LE CONTEXT HEADER ---
            # On préfixe le chunk avec le contexte pour que le LLM sache d'où il vient
            context_header = (
                f"[Contexte : Rapport de {company_name}, fichier '{file_name}', page {page_num}]\n\n"
            )

            chunk_with_header = context_header + chunk

            all_chunks.append({
                "Entreprise": company_name,
                "Fichier_Source": file_name,
                "Page": page_num,
                "Chunk_ID": chunk_id,
                "Texte_Avec_Contexte": chunk_with_header,  # Ce qu'on enverra au LLM
                "Texte_Brut": chunk,                        # Ce qu'on garde pour l'analyse
                "Longueur": len(chunk)
            })
            chunk_id += 1

    return all_chunks


def main():
    if not RAW_DATA_DIR.exists():
        print(f"❌ Dossier {RAW_DATA_DIR} introuvable.")
        return

    all_chunks = []

    for company_dir in RAW_DATA_DIR.iterdir():
        if company_dir.is_dir():
            company_name = company_dir.name
            print(f"📂 {company_name}")

            for pdf_file in company_dir.glob("*.pdf"):
                print(f"   📄 {pdf_file.name}")

                # 1. Extraction page par page
                pages = extract_text_with_pages(pdf_file)
                if not pages:
                    continue

                # 2. Chunking sémantique + contexte
                chunks = chunk_with_context(pages, company_name, pdf_file.name)
                all_chunks.extend(chunks)
                print(f"      → {len(chunks)} chunks générés")

    # 3. Sauvegarde
    df = pd.DataFrame(all_chunks)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")

    print("\n" + "="*50)
    print(f"✅ TERMINÉ : {len(df)} chunks générés")
    print(f"📁 Sauvegardé : {OUTPUT_FILE}")
    print("="*50)
    print("\n📊 Chunks par entreprise :")
    print(df.groupby("Entreprise")["Chunk_ID"].count())

if __name__ == "__main__":
    main()
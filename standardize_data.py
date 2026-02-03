#!/usr/bin/env python3
"""
Data Standardization Script
Normalizes multi-language repair data into standardized English categories
using translation and fuzzy matching.
"""

import pandas as pd
import re
from pathlib import Path
from fuzzywuzzy import fuzz, process
from deep_translator import GoogleTranslator
from langdetect import detect, LangDetectException
import time

# Translation dictionary for common terms
TRANSLATIONS = {
    # German
    'bohrmaschine': 'drill',
    'akkuschrauber': 'cordless drill',
    'akkubohrer': 'cordless drill',
    'heckenschere': 'hedge trimmer',
    'kettensäge': 'chainsaw',
    'stichsäge': 'jigsaw',
    'winkelschleifer': 'angle grinder',
    'schleifer': 'grinder',
    'rasentrimmer': 'grass trimmer',
    'gartenhäcksler': 'garden shredder',
    'tauchpumpe': 'submersible pump',
    'bohrhammer': 'hammer drill',
    'handkreissäge': 'circular saw',
    'kompressor': 'compressor',
    'bandschleifer': 'belt sander',
    'laubbläser': 'leaf blower',
    'rasenmäher': 'lawn mower',
    'hochdruckreiniger': 'pressure washer',
    'kreissäge': 'circular saw',
    'schraubendreher': 'screwdriver',

    # French
    'taille haie': 'hedge trimmer',
    'foreuse': 'drill',
    'ponceuse': 'sander',
    'coupe bordure': 'strimmer',
    'nettoyeur haute pression': 'pressure washer',
    'disqueuse': 'angle grinder',
    'perceuse': 'drill',
    'meuleuse': 'grinder',
    'scie sauteuse': 'jigsaw',
    'tronçonneuse': 'chainsaw',
    'debroussailleuse': 'brush cutter',
    'souffleur': 'leaf blower',
    'tondeuse': 'lawn mower',

    # Danish
    'boremaskine': 'drill',
    'slibemaskine': 'grinder',
    'stiksav': 'jigsaw',
    'hækkeklipper': 'hedge trimmer',
    'kædesav': 'chainsaw',
    'højtryksrenser': 'pressure washer',

    # Dutch
    'boormachine': 'drill',
    'slijpmachine': 'grinder',
    'decoupeerzaag': 'jigsaw',
    'heggenschaar': 'hedge trimmer',
    'kettingzaag': 'chainsaw',
    'hogedrukreiniger': 'pressure washer',

    # Other common terms
    'karcher': 'pressure washer',
    'water blaster': 'pressure washer',
    'jet washer': 'pressure washer',
    'high-pressure cleaner': 'pressure washer',
    'steam cleaner': 'steam cleaner',
    'steam mop': 'steam mop',
    'clipper': 'trimmer',
}

# Standardized tool categories
STANDARD_CATEGORIES = {
    'drill': ['drill', 'power drill', 'electric drill', 'screw drill', 'hammer drill',
              'cordless drill', 'impact drill', 'rotary drill'],
    'sander': ['sander', 'belt sander', 'orbital sander', 'disc sander', 'palm sander',
               'random orbital sander'],
    'grinder': ['grinder', 'angle grinder', 'disc grinder', 'disc cutter', 'bench grinder'],
    'jigsaw': ['jigsaw', 'jigsaw tool', 'sabre saw'],
    'circular_saw': ['circular saw', 'skill saw', 'hand circular saw'],
    'chainsaw': ['chainsaw', 'chain saw'],
    'hedge_trimmer': ['hedge trimmer', 'hedge shear', 'hedge cutter', 'electric hedge trimmer'],
    'grass_trimmer': ['grass trimmer', 'strimmer', 'line trimmer', 'weed eater', 'brush cutter',
                      'string trimmer', 'lawn edger'],
    'leaf_blower': ['leaf blower', 'blower', 'garden blower'],
    'pressure_washer': ['pressure washer', 'power washer', 'jet washer', 'water blaster',
                        'high-pressure cleaner', 'karcher'],
    'steam_cleaner': ['steam cleaner', 'steam generator'],
    'steam_mop': ['steam mop'],
    'lawn_mower': ['lawn mower', 'mower', 'grass cutter'],
    'garden_shredder': ['garden shredder', 'wood chipper', 'shredder'],
    'compressor': ['compressor', 'air compressor'],
    'router': ['router', 'wood router', 'palm router'],
    'planer': ['planer', 'electric planer', 'power planer'],
    'multitool': ['multitool', 'multi-tool', 'oscillating tool'],
    'screwdriver': ['screwdriver', 'electric screwdriver'],
    'nailer': ['nailer', 'nail gun', 'stapler', 'brad nailer'],
    'saw': ['saw', 'reciprocating saw', 'sabre saw'],
    'welder': ['welder', 'welding machine'],
    'vacuum': ['vacuum', 'shop vac', 'wet dry vacuum'],
    'pump': ['pump', 'water pump', 'submersible pump'],
    'tile_cutter': ['tile cutter', 'tile saw'],
    'heat_gun': ['heat gun', 'hot air gun'],
    'sewing_machine': ['sewing machine'],
    'soldering_iron': ['soldering iron', 'soldering station'],
    'general_power_tool': ['power tool', 'diy tool', 'electric tool', 'tool'],
}

def translate_text(text):
    """Translate common terms to English."""
    if pd.isna(text):
        return text

    text_lower = text.lower()

    # Check each translation
    for foreign, english in TRANSLATIONS.items():
        if foreign in text_lower:
            return english

    return text

def extract_tool_name(category_text):
    """Extract the actual tool name from the category string."""
    if pd.isna(category_text):
        return None

    # Split by ~ and take the last part (the actual tool name)
    if '~' in category_text:
        parts = category_text.split('~')
        tool_name = parts[-1].strip()
    else:
        tool_name = category_text.strip()

    # Translate if needed
    translated = translate_text(tool_name)

    return translated.lower()

def standardize_category(tool_name, threshold=80):
    """
    Map a tool name to a standardized category using fuzzy matching.

    Args:
        tool_name: The tool name to standardize
        threshold: Minimum fuzzy match score (0-100)

    Returns:
        Standardized category name
    """
    if pd.isna(tool_name) or tool_name is None:
        return 'Unknown'

    tool_name_lower = tool_name.lower()

    # First, try exact substring matching
    for standard_cat, variations in STANDARD_CATEGORIES.items():
        for variation in variations:
            if variation in tool_name_lower or tool_name_lower in variation:
                return standard_cat.replace('_', ' ').title()

    # If no exact match, try fuzzy matching
    best_match = None
    best_score = 0
    best_category = None

    for standard_cat, variations in STANDARD_CATEGORIES.items():
        for variation in variations:
            score = fuzz.ratio(tool_name_lower, variation)
            if score > best_score:
                best_score = score
                best_match = variation
                best_category = standard_cat

    if best_score >= threshold:
        return best_category.replace('_', ' ').title()

    # If still no match, return "Other Power Tool"
    return 'Other Power Tool'

def translate_to_english(text, max_retries=3):
    """
    Translate text to English using Google Translate.

    Args:
        text: Text to translate
        max_retries: Maximum number of retry attempts

    Returns:
        Translated text or original if translation fails
    """
    if pd.isna(text) or not text or not isinstance(text, str):
        return text

    # Clean text
    text = str(text).strip()

    # Skip very short text
    if len(text) < 3:
        return text

    try:
        # Detect language
        try:
            lang = detect(text)
        except LangDetectException:
            # If detection fails, assume it needs translation
            lang = 'unknown'

        # Skip if already English
        if lang == 'en':
            return text

        # Translate to English
        for attempt in range(max_retries):
            try:
                translator = GoogleTranslator(source='auto', target='en')
                translated = translator.translate(text)

                # If translation succeeded and is different, return it
                if translated and translated != text:
                    return translated
                else:
                    return text

            except Exception as e:
                if attempt < max_retries - 1:
                    # Wait a bit before retry (exponential backoff)
                    time.sleep(0.5 * (2 ** attempt))
                    continue
                else:
                    # Final attempt failed, return original
                    print(f"  Warning: Translation failed for text: {text[:50]}... - {str(e)}")
                    return text

    except Exception as e:
        # Any other error, return original
        return text

def translate_dataframe_column(df, column_name, output_file, batch_size=50, save_interval=50):
    """
    Translate a column in a dataframe with progress reporting and incremental saving.

    Args:
        df: DataFrame to process
        column_name: Name of column to translate
        output_file: Path to save incremental progress
        batch_size: Process in batches to show progress
        save_interval: Save to disk every N rows

    Returns:
        DataFrame with translated column added
    """
    if column_name not in df.columns:
        print(f"  Warning: Column '{column_name}' not found in dataframe")
        return df

    print(f"\nTranslating '{column_name}' column to English...")

    # Check if we can resume from existing file
    translated_col_name = f"{column_name}_english"
    resume_from = 0

    if Path(output_file).exists():
        print(f"  Found existing file, checking for resume capability...")
        try:
            existing_df = pd.read_csv(output_file)
            if translated_col_name in existing_df.columns:
                # Count how many are already translated
                resume_from = existing_df[translated_col_name].notna().sum()
                if resume_from > 0:
                    print(f"  Resuming from row {resume_from:,}")
                    df = existing_df
        except Exception as e:
            print(f"  Could not resume: {e}")
            resume_from = 0

    # Add translation column if it doesn't exist
    if translated_col_name not in df.columns:
        df[translated_col_name] = pd.NA

    # Get items that need translation
    to_translate = df[column_name].notna() & df[translated_col_name].isna()
    total = to_translate.sum()

    if total == 0:
        print(f"  All items already translated!")
        return df

    print(f"  Total items to translate: {total:,}")

    # Process and save incrementally
    processed = 0
    save_counter = 0

    for idx in df[to_translate].index:
        text = df.loc[idx, column_name]
        df.loc[idx, translated_col_name] = translate_to_english(text)

        processed += 1
        save_counter += 1

        # Save progress periodically
        if save_counter >= save_interval:
            df.to_csv(output_file, index=False)
            save_counter = 0
            print(f"  Progress: {resume_from + processed:,} / {resume_from + total:,} ({(resume_from + processed)/(resume_from + total)*100:.1f}%) - Saved checkpoint")
            # Small delay to avoid rate limiting
            time.sleep(0.2)
        elif processed % batch_size == 0:
            print(f"  Progress: {resume_from + processed:,} / {resume_from + total:,} ({(resume_from + processed)/(resume_from + total)*100:.1f}%)")

    # Final save
    df.to_csv(output_file, index=False)
    print(f"  ✓ Translation complete: {resume_from + processed:,} items total - Final save done")

    return df

def standardize_dataframe(df, column='partner_product_category', translate_problems=False, output_file=None):
    """
    Add standardized category columns to a dataframe.

    Args:
        df: DataFrame to process
        column: Column containing the original categories
        translate_problems: If True, translate the 'problem' column to English
        output_file: Path to save progress incrementally (required if translate_problems=True)

    Returns:
        DataFrame with added standardized columns
    """
    print(f"Standardizing {len(df)} records...")

    # Extract tool names
    df['extracted_tool_name'] = df[column].apply(extract_tool_name)

    # Standardize categories
    df['standardized_tool_category'] = df['extracted_tool_name'].apply(standardize_category)

    # Translate problem descriptions if requested
    if translate_problems and 'problem' in df.columns:
        if output_file is None:
            raise ValueError("output_file must be provided when translate_problems=True")
        df = translate_dataframe_column(df, 'problem', output_file)

    # Report statistics
    print(f"\nStandardization Results:")
    print(f"  Original unique categories: {df[column].nunique()}")
    print(f"  Standardized categories: {df['standardized_tool_category'].nunique()}")
    if translate_problems and 'problem_english' in df.columns:
        translated_count = df['problem_english'].notna().sum()
        print(f"  Problem descriptions translated: {translated_count:,}")
    print(f"\nTop 10 Standardized Categories:")
    print(df['standardized_tool_category'].value_counts().head(10))

    return df

def create_standardized_dataset(input_file, output_file, category_filter='Power tool', translate_problems=False):
    """
    Create a standardized version of the repair dataset.

    Args:
        input_file: Path to input CSV
        output_file: Path to output CSV
        category_filter: Product category to filter (or None for all)
        translate_problems: If True, translate problem descriptions to English
    """
    print(f"Loading data from {input_file}...")
    df = pd.read_csv(input_file)

    if category_filter:
        print(f"Filtering for category: {category_filter}")
        df_filtered = df[df['product_category'] == category_filter].copy()
    else:
        df_filtered = df.copy()

    print(f"Processing {len(df_filtered)} records...")

    # Standardize (pass output_file for incremental saves during translation)
    df_standardized = standardize_dataframe(
        df_filtered,
        translate_problems=translate_problems,
        output_file=output_file if translate_problems else None
    )

    # Final save (may be redundant if translation already saved, but ensures consistency)
    print(f"\nSaving final data to {output_file}...")
    df_standardized.to_csv(output_file, index=False)

    print("✓ Complete!")

    return df_standardized

def main():
    """Main execution function."""
    import argparse

    parser = argparse.ArgumentParser(
        description='Standardize multi-language repair data'
    )
    parser.add_argument('--input', '-i',
                       default='aggregate_data/OpenRepairData_v0.3_aggregate_202507.csv',
                       help='Input CSV file')
    parser.add_argument('--output', '-o',
                       default='aggregate_data/powertools_standardized.csv',
                       help='Output CSV file')
    parser.add_argument('--category', '-c',
                       default='Power tool',
                       help='Product category to filter (default: Power tool)')
    parser.add_argument('--all', '-a', action='store_true',
                       help='Process all categories, not just power tools')
    parser.add_argument('--translate', '-t', action='store_true',
                       help='Translate problem descriptions to English (slower)')

    args = parser.parse_args()

    category = None if args.all else args.category

    df_standardized = create_standardized_dataset(
        args.input,
        args.output,
        category,
        translate_problems=args.translate
    )

    # Show mapping examples
    print("\n" + "="*70)
    print("EXAMPLE MAPPINGS:")
    print("="*70)
    sample = df_standardized[['partner_product_category', 'standardized_tool_category']].drop_duplicates()
    for _, row in sample.head(30).iterrows():
        print(f"{row['partner_product_category']}")
        print(f"  → {row['standardized_tool_category']}\n")

if __name__ == '__main__':
    main()

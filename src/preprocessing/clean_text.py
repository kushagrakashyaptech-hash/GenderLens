"""
GenderLens-NLP Text Preprocessing

Text normalization, cleaning, and Discord-specific handling.
"""

import re
import unicodedata
from typing import Optional, List, Dict, Any
from dataclasses import dataclass


@dataclass
class CleanedText:
    """Result of text cleaning with both original and cleaned versions."""
    original: str
    cleaned: str
    metadata: Dict[str, Any]


class TextCleaner:
    """Text cleaner preserving context for bias detection."""
    
    # Discord mention patterns
    USER_MENTION_PATTERN = re.compile(r"<@!?(\d+)>")
    ROLE_MENTION_PATTERN = re.compile(r"<@&(\d+)>")
    CHANNEL_MENTION_PATTERN = re.compile(r"<#(\d+)>")
    CUSTOM_EMOJI_PATTERN = re.compile(r"<a?:(\w+):(\d+)>")
    URL_PATTERN = re.compile(r"https?://\S+|www\.\S+")
    
    # Repeated character pattern (3+ repetitions)
    REPEATED_CHAR_PATTERN = re.compile(r"(.)\1{2,}")
    
    def __init__(
        self,
        normalize_unicode: bool = True,
        handle_urls: bool = True,
        handle_mentions: bool = True,
        handle_emojis: bool = True,
        handle_custom_emojis: bool = True,
        normalize_repeated_chars: bool = True,
        preserve_slang: bool = True,
        handle_contractions: bool = True,
        remove_stopwords: bool = False,
    ):
        self.normalize_unicode = normalize_unicode
        self.handle_urls = handle_urls
        self.handle_mentions = handle_mentions
        self.handle_emojis = handle_emojis
        self.handle_custom_emojis = handle_custom_emojis
        self.normalize_repeated_chars = normalize_repeated_chars
        self.preserve_slang = preserve_slang
        self.handle_contractions = handle_contractions
        self.remove_stopwords = remove_stopwords
        
        # Contraction mapping (common English)
        self.contractions = {
            "won't": "will not",
            "can't": "cannot",
            "n't": " not",
            "'re": " are",
            "'ve": " have",
            "'ll": " will",
            "'d": " would",
            "'m": " am",
            "'s": " is",
        }
        
        # Common gaming/discord slang to preserve
        self.slang_terms = {
            "gg", "wp", "gl", "hf", "ez", "op", "nerf", "buff", "meta",
            "smurf", "noob", "newb", "pro", "carry", "feed", "tilt",
            "toxic", "salty", "rage", "afk", "brb", "gtg", "lol", "lmao",
            "rofl", "omg", "wtf", "idk", "tbh", "imo", "imho", "afaik",
            "irl", "nsfw", "sfw", "dm", "pm", "mod", "admin", "owner",
            "bot", "nitro", "server", "guild", "channel", "voice", "vc",
            "stream", "live", "vod", "clip", "highlight", "pog", "kekw",
            "monka", "pepe", "kappa", "bingus", "sus", "impostor", "crewmate",
        }
    
    def clean(self, text: str) -> CleanedText:
        """Clean text while preserving original."""
        if not isinstance(text, str):
            text = str(text)
        
        original = text
        metadata = {
            "original_length": len(text),
            "urls_found": 0,
            "mentions_found": 0,
            "custom_emojis_found": 0,
            "repeated_chars_normalized": 0,
        }
        
        # Unicode normalization
        if self.normalize_unicode:
            text = unicodedata.normalize("NFKC", text)
        
        # Handle URLs
        if self.handle_urls:
            urls = self.URL_PATTERN.findall(text)
            metadata["urls_found"] = len(urls)
            text = self.URL_PATTERN.sub("[URL]", text)
        
        # Handle mentions
        if self.handle_mentions:
            user_mentions = self.USER_MENTION_PATTERN.findall(text)
            role_mentions = self.ROLE_MENTION_PATTERN.findall(text)
            channel_mentions = self.CHANNEL_MENTION_PATTERN.findall(text)
            metadata["mentions_found"] = len(user_mentions) + len(role_mentions) + len(channel_mentions)
            text = self.USER_MENTION_PATTERN.sub("@user", text)
            text = self.ROLE_MENTION_PATTERN.sub("@role", text)
            text = self.CHANNEL_MENTION_PATTERN.sub("#channel", text)
        
        # Handle custom emojis
        if self.handle_custom_emojis:
            custom_emojis = self.CUSTOM_EMOJI_PATTERN.findall(text)
            metadata["custom_emojis_found"] = len(custom_emojis)
            text = self.CUSTOM_EMOJI_PATTERN.sub(r":\1:", text)
        
        # Handle standard emojis (preserve but normalize)
        if self.handle_emojis:
            # Keep emojis as-is for now - they carry sentiment
            pass
        
        # Normalize repeated characters (e.g., "sooooo" -> "soo")
        if self.normalize_repeated_chars:
            def replace_repeated(match):
                metadata["repeated_chars_normalized"] += 1
                return match.group(1) * 2
            text = self.REPEATED_CHAR_PATTERN.sub(replace_repeated, text)
        
        # Handle contractions
        if self.handle_contractions:
            for contraction, expansion in self.contractions.items():
                text = text.replace(contraction, expansion)
                text = text.replace(contraction.capitalize(), expansion.capitalize())
        
        # Normalize whitespace
        text = re.sub(r"\s+", " ", text).strip()
        
        metadata["cleaned_length"] = len(text)
        
        return CleanedText(original=original, cleaned=text, metadata=metadata)
    
    def clean_batch(self, texts: List[str]) -> List[CleanedText]:
        """Clean multiple texts."""
        return [self.clean(t) for t in texts]


def create_default_cleaner() -> TextCleaner:
    """Create a TextCleaner with default settings for GenderLens-NLP."""
    return TextCleaner(
        normalize_unicode=True,
        handle_urls=True,
        handle_mentions=True,
        handle_emojis=True,
        handle_custom_emojis=True,
        normalize_repeated_chars=True,
        preserve_slang=True,
        handle_contractions=True,
        remove_stopwords=False,  # Don't remove stopwords by default
    )

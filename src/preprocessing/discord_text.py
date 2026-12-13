"""
GenderLens-NLP Discord-Specific Text Processing

Specialized handling for Discord message formats.
"""

import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from .clean_text import TextCleaner, CleanedText


@dataclass
class DiscordMessage:
    """Parsed Discord message with extracted components."""
    content: str
    mentions: List[str]
    channels: List[str]
    roles: List[str]
    custom_emojis: List[Dict[str, str]]
    urls: List[str]
    code_blocks: List[str]
    inline_code: List[str]


class DiscordTextProcessor:
    """Process Discord-specific message formats."""
    
    # Discord markdown patterns
    CODE_BLOCK_PATTERN = re.compile(r"```[\s\S]*?```")
    INLINE_CODE_PATTERN = re.compile(r"`[^`]+`")
    BOLD_PATTERN = re.compile(r"\*\*([^*]+)\*\*")
    ITALIC_PATTERN = re.compile(r"\*([^*]+)\*")
    UNDERLINE_PATTERN = re.compile(r"__([^_]+)__")
    STRIKETHROUGH_PATTERN = re.compile(r"~~([^~]+)~~")
    SPOILER_PATTERN = re.compile(r"\|\|([^|]+)\|\|")
    QUOTE_PATTERN = re.compile(r"^>\s*(.+)$", re.MULTILINE)
    
    def __init__(self, cleaner=None):
        self.cleaner = cleaner or TextCleaner()
    
    def parse_message(self, content):
        """Extract Discord-specific components from message."""
        mentions = re.findall(r"<@!?(\d+)>", content)
        channels = re.findall(r"<#(\d+)>", content)
        roles = re.findall(r"<@&(\d+)>", content)
        custom_emojis = [
            {"name": m[0], "id": m[1]} 
            for m in re.findall(r"<a?:(\w+):(\d+)>", content)
        ]
        urls = re.findall(r"https?://\S+|www\.\S+", content)
        code_blocks = self.CODE_BLOCK_PATTERN.findall(content)
        inline_code = self.INLINE_CODE_PATTERN.findall(content)
        
        return DiscordMessage(
            content=content,
            mentions=mentions,
            channels=channels,
            roles=roles,
            custom_emojis=custom_emojis,
            urls=urls,
            code_blocks=code_blocks,
            inline_code=inline_code,
        )
    
    def strip_markdown(self, text):
        """Remove Discord markdown formatting."""
        text = self.CODE_BLOCK_PATTERN.sub("", text)
        text = self.INLINE_CODE_PATTERN.sub("", text)
        text = self.BOLD_PATTERN.sub(r"\1", text)
        text = self.ITALIC_PATTERN.sub(r"\1", text)
        text = self.UNDERLINE_PATTERN.sub(r"\1", text)
        text = self.STRIKETHROUGH_PATTERN.sub(r"\1", text)
        text = self.SPOILER_PATTERN.sub(r"\1", text)
        text = self.QUOTE_PATTERN.sub(r"\1", text)
        return text
    
    def extract_text_for_analysis(self, content, strip_markdown=True):
        """Extract plain text suitable for NLP analysis."""
        if strip_markdown:
            content = self.strip_markdown(content)
        cleaned = self.cleaner.clean(content)
        return cleaned.cleaned
    
    def process_batch(self, contents):
        """Process multiple Discord messages."""
        results = []
        for content in contents:
            parsed = self.parse_message(content)
            text_for_analysis = self.extract_text_for_analysis(content)
            results.append({
                "original": content,
                "parsed": parsed,
                "text_for_analysis": text_for_analysis,
            })
        return results

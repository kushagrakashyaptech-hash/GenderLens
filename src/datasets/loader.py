"""
GenderLens-NLP Dataset Loader

Modular data ingestion supporting CSV, JSON, JSONL, Parquet formats
with schema validation and provenance tracking.
"""

from pathlib import Path
from typing import Optional, Dict, Any, List, Union
from dataclasses import dataclass, field
from enum import Enum
import pandas as pd
import json
import logging

from config.labels import BiasLabel, validate_label
from config.settings import settings

logger = logging.getLogger(__name__)


class DataFormat(str, Enum):
    """Supported data formats."""
    CSV = "csv"
    JSON = "json"
    JSONL = "jsonl"
    PARQUET = "parquet"


class DataSourceType(str, Enum):
    """Types of data sources for provenance tracking."""
    SYNTHETIC_DISCORD_STYLE = "synthetic_discord_style"
    PUBLIC_RESEARCH_DATASET = "public_research_dataset"
    RESEARCHER_PROVIDED = "researcher_provided"
    AUTHORISED_DISCORD_EXPORT = "authorised_discord_export"
    UNKNOWN = "unknown"


@dataclass
class DataSourceInfo:
    """Metadata about a data source for provenance tracking."""
    name: str
    source_type: DataSourceType
    source_url: Optional[str] = None
    license: Optional[str] = None
    collection_method: Optional[str] = None
    date_acquired: Optional[str] = None
    annotation_methodology: Optional[str] = None
    known_limitations: Optional[str] = None
    is_synthetic: bool = True
    additional_metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DatasetSchema:
    """Expected schema for GenderLens-NLP datasets."""
    required_columns: List[str] = field(default_factory=lambda: [
        "message_id",
        "conversation_id", 
        "domain",
        "message_text",
        "language",
        "bias_label",
        "bias_type",
        "target",
        "context_available",
        "data_source",
        "annotation_method",
        "is_real_discord_data",
    ])
    optional_columns: List[str] = field(default_factory=lambda: [
        "template_id",
        "annotator_id",
        "annotation_confidence",
        "timestamp",
        "platform",
        "channel_id",
        "user_id_hash",
    ])
    
    # Expected values for categorical columns
    valid_domains: List[str] = field(default_factory=lambda: [
        "gaming", "education", "technology", "livestreaming", "other"
    ])
    valid_languages: List[str] = field(default_factory=lambda: [
        "en", "es", "fr", "de", "other"
    ])
    valid_bias_types: List[str] = field(default_factory=lambda: [
        "hostile", "benevolent", "ambivalent", "neutral", "other"
    ])
    valid_targets: List[str] = field(default_factory=lambda: [
        "women", "men", "nonbinary", "gender_general", "specific_individual", "other"
    ])


class DatasetValidator:
    """Validates dataset schema, values, and quality."""
    
    def __init__(self, schema: Optional[DatasetSchema] = None):
        self.schema = schema or DatasetSchema()
        self.errors: List[str] = []
        self.warnings: List[str] = []
    
    def validate(self, df: pd.DataFrame) -> bool:
        """Run all validation checks. Returns True if valid."""
        self.errors = []
        self.warnings = []
        
        self._check_required_columns(df)
        self._check_column_types(df)
        self._check_label_values(df)
        self._check_categorical_values(df)
        self._check_missing_values(df)
        self._check_duplicates(df)
        self._check_text_quality(df)
        
        return len(self.errors) == 0
    
    def _check_required_columns(self, df: pd.DataFrame) -> None:
        missing = set(self.schema.required_columns) - set(df.columns)
        if missing:
            self.errors.append(f"Missing required columns: {missing}")
    
    def _check_column_types(self, df: pd.DataFrame) -> None:
        # Check message_text is string
        if "message_text" in df.columns:
            non_string = df["message_text"].apply(lambda x: not isinstance(x, str)).sum()
            if non_string > 0:
                self.warnings.append(f"message_text has {non_string} non-string values")
        
        # Check boolean columns
        for col in ["context_available", "is_real_discord_data"]:
            if col in df.columns:
                non_bool = df[col].apply(lambda x: not isinstance(x, (bool, int))).sum()
                if non_bool > 0:
                    self.warnings.append(f"{col} has {non_bool} non-boolean values")
    
    def _check_label_values(self, df: pd.DataFrame) -> None:
        if "bias_label" not in df.columns:
            return
        
        valid_labels = {l.value for l in BiasLabel}
        invalid = set(df["bias_label"].unique()) - valid_labels
        if invalid:
            self.errors.append(f"Invalid bias_label values: {invalid}. Valid: {valid_labels}")
    
    def _check_categorical_values(self, df: pd.DataFrame) -> None:
        checks = [
            ("domain", self.schema.valid_domains),
            ("language", self.schema.valid_languages),
            ("bias_type", self.schema.valid_bias_types),
            ("target", self.schema.valid_targets),
        ]
        
        for col, valid_values in checks:
            if col in df.columns:
                invalid = set(df[col].dropna().unique()) - set(valid_values)
                if invalid:
                    self.warnings.append(f"{col} has unexpected values: {invalid}")
    
    def _check_missing_values(self, df: pd.DataFrame) -> None:
        missing = df[self.schema.required_columns].isnull().sum()
        for col, count in missing.items():
            if count > 0:
                pct = count / len(df) * 100
                if pct > 5:
                    self.errors.append(f"{col} has {count} ({pct:.1f}%) missing values")
                else:
                    self.warnings.append(f"{col} has {count} ({pct:.1f}%) missing values")
    
    def _check_duplicates(self, df: pd.DataFrame) -> None:
        if "message_id" in df.columns:
            dup_count = df.duplicated(subset=["message_id"]).sum()
            if dup_count > 0:
                self.warnings.append(f"Found {dup_count} duplicate message_id values")
        
        # Full row duplicates
        full_dup = df.duplicated().sum()
        if full_dup > 0:
            self.warnings.append(f"Found {full_dup} fully duplicated rows")
    
    def _check_text_quality(self, df: pd.DataFrame) -> None:
        if "message_text" not in df.columns:
            return
        
        # Empty strings
        empty = (df["message_text"].str.strip() == "").sum()
        if empty > 0:
            self.warnings.append(f"Found {empty} empty message_text values")
        
        # Very short texts
        short = (df["message_text"].str.len() < 3).sum()
        if short > 0:
            self.warnings.append(f"Found {short} messages shorter than 3 characters")
        
        # Very long texts
        long = (df["message_text"].str.len() > 5000).sum()
        if long > 0:
            self.warnings.append(f"Found {long} messages longer than 5000 characters")


class DataLoader:
    """Loads datasets from various formats with validation."""
    
    def __init__(self, validator: Optional[DatasetValidator] = None):
        self.validator = validator or DatasetValidator()
        self.source_registry: Dict[str, DataSourceInfo] = {}
    
    def register_source(self, source: DataSourceInfo) -> None:
        """Register a data source for provenance tracking."""
        self.source_registry[source.name] = source
        logger.info(f"Registered data source: {source.name} ({source.source_type.value})")
    
    def load(
        self,
        path: Union[str, Path],
        format: Optional[DataFormat] = None,
        source_name: Optional[str] = None,
        validate: bool = True,
        **kwargs
    ) -> pd.DataFrame:
        """Load a dataset from file."""
        path = Path(path)
        
        if format is None:
            format = self._infer_format(path)
        
        logger.info(f"Loading {format.value} dataset from {path}")
        
        if format == DataFormat.CSV:
            df = pd.read_csv(path, **kwargs)
        elif format == DataFormat.JSON:
            df = pd.read_json(path, **kwargs)
        elif format == DataFormat.JSONL:
            df = pd.read_json(path, lines=True, **kwargs)
        elif format == DataFormat.PARQUET:
            df = pd.read_parquet(path, **kwargs)
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        logger.info(f"Loaded {len(df)} rows, {len(df.columns)} columns")
        
        if validate:
            is_valid = self.validator.validate(df)
            if not is_valid:
                for err in self.validator.errors:
                    logger.error(f"Validation error: {err}")
                raise ValueError(f"Dataset validation failed: {self.validator.errors}")
            for warn in self.validator.warnings:
                logger.warning(f"Validation warning: {warn}")
        
        # Add source metadata if provided
        if source_name and source_name in self.source_registry:
            source = self.source_registry[source_name]
            df["_source_name"] = source.name
            df["_source_type"] = source.source_type.value
            df["_is_synthetic"] = source.is_synthetic
        
        return df
    
    def load_multiple(
        self,
        paths: List[Union[str, Path]],
        format: Optional[DataFormat] = None,
        source_names: Optional[List[str]] = None,
        **kwargs
    ) -> pd.DataFrame:
        """Load and concatenate multiple datasets."""
        if source_names is None:
            source_names = [None] * len(paths)
        
        dfs = []
        for path, source_name in zip(paths, source_names):
            df = self.load(path, format, source_name, **kwargs)
            dfs.append(df)
        
        combined = pd.concat(dfs, ignore_index=True)
        logger.info(f"Combined {len(dfs)} datasets: {len(combined)} total rows")
        return combined
    
    def _infer_format(self, path: Path) -> DataFormat:
        suffix = path.suffix.lower()
        if suffix == ".csv":
            return DataFormat.CSV
        elif suffix == ".json":
            return DataFormat.JSON
        elif suffix in [".jsonl", ".ndjson"]:
            return DataFormat.JSONL
        elif suffix == ".parquet":
            return DataFormat.PARQUET
        else:
            raise ValueError(f"Cannot infer format from extension: {suffix}")


def create_synthetic_source_info() -> DataSourceInfo:
    """Create source info for the synthetic development dataset."""
    return DataSourceInfo(
        name="synthetic_discord_450k",
        source_type=DataSourceType.SYNTHETIC_DISCORD_STYLE,
        source_url="internal_generation",
        license="research_use_only",
        collection_method="template_based_generation",
        date_acquired="2024-01-01",
        annotation_methodology="template_assigned_synthetic_label",
        known_limitations=(
            "Template-generated synthetic data. Not real Discord messages. "
            "Labels assigned by template, not human annotation. "
            "Limited linguistic diversity. May not generalise to real communities."
        ),
        is_synthetic=True,
        additional_metadata={
            "num_messages": 450000,
            "domains": ["gaming", "education", "technology", "livestreaming"],
            "labels": [l.value for l in BiasLabel],
        }
    )

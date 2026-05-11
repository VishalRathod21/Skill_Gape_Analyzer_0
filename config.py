from dataclasses import dataclass
from typing import Dict, Any
import json
import os


@dataclass
class ThemeColors:
    """Color scheme configuration"""
    # Dark theme colors
    bg: str = "#0F1117"                    # deep navy-black
    panel: str = "#1A1D27"                 # slightly lighter panel
    card: str = "#21263A"                  # card / frame background
    border: str = "#2E3350"                # subtle border
    accent: str = "#4F8EF7"                # primary blue accent
    accent2: str = "#A259FF"               # purple accent
    success: str = "#3DDC97"                # green — matches
    warning: str = "#FFB23F"               # amber — partial
    danger: str = "#FF5C5C"                # red — missing / gaps
    text: str = "#E8EAF6"                  # primary text
    muted: str = "#8892B0"                 # secondary text
    white: str = "#FFFFFF"
    tag_match: str = "#1B3A2B"             # matched skill chip background
    tag_miss: str = "#3A1B1B"              # missing skill chip background
    
    # Light theme colors (for future implementation)
    light_bg: str = "#FFFFFF"
    light_panel: str = "#F8F9FA"
    light_card: str = "#FFFFFF"
    light_border: str = "#DEE2E6"
    light_accent: str = "#007BFF"
    light_text: str = "#212529"
    light_muted: str = "#6C757D"


@dataclass
class UIConfig:
    """UI configuration settings"""
    window_width: int = 820
    window_height: int = 720
    min_width: int = 720
    min_height: int = 600
    
    # Font settings
    font_family: str = "Arial"
    code_font_family: str = "Consolas"
    
    # Animation settings
    animation_steps: int = 40
    animation_delay_ms: int = 16
    
    # Layout settings
    padding_large: int = 20
    padding_medium: int = 14
    padding_small: int = 8
    padding_tiny: int = 4
    
    # Skill chip settings
    chip_max_width: int = 560
    chip_font_size: int = 9
    
    # Ring canvas settings
    ring_size: int = 130
    ring_thickness: int = 18


@dataclass
class AnalysisConfig:
    """Analysis algorithm configuration"""
    # Matching thresholds
    high_match_threshold: float = 0.8
    medium_match_threshold: float = 0.6
    low_match_threshold: float = 0.4
    
    # Skill difficulty weights
    beginner_weight: float = 1.0
    intermediate_weight: float = 1.5
    advanced_weight: float = 2.0
    
    # Market demand weights
    demand_weight: float = 0.3
    difficulty_weight: float = 0.2
    match_weight: float = 0.5
    
    # Salary calculation
    base_salary: int = 60000
    salary_range_multiplier: float = 0.2


@dataclass
class DatabaseConfig:
    """Database configuration"""
    db_name: str = "skill_gap.db"
    profiles_file: str = "user_profiles.json"
    cache_file: str = "analysis_cache.json"
    
    # Backup settings
    auto_backup: bool = True
    backup_interval_hours: int = 24
    max_backups: int = 7


@dataclass
class AppConfig:
    """Main application configuration"""
    app_name: str = "Skill Gap Analyzer"
    app_version: str = "2.0.0"
    app_description: str = "Find your path. Close the gap. Land the role."
    
    # Feature flags
    enable_user_profiles: bool = True
    enable_advanced_analytics: bool = True
    enable_export: bool = True
    enable_themes: bool = False  # Future feature
    enable_caching: bool = True
    
    # Debug settings
    debug_mode: bool = False
    log_level: str = "INFO"
    
    # Performance settings
    max_skill_suggestions: int = 10
    cache_expiry_hours: int = 24
    
    # Integration settings (future features)
    coursera_api_enabled: bool = False
    udemy_api_enabled: bool = False
    linkedin_api_enabled: bool = False


class ConfigManager:
    """Configuration manager for the application"""
    
    def __init__(self):
        self.themes = ThemeColors()
        self.ui = UIConfig()
        self.analysis = AnalysisConfig()
        self.database = DatabaseConfig()
        self.app = AppConfig()
        
        # Load custom configuration if exists
        self._load_custom_config()
    
    def _load_custom_config(self):
        """Load custom configuration from file"""
        config_file = "app_config.json"
        if os.path.exists(config_file):
            try:
                with open(config_file, "r") as f:
                    custom_config = json.load(f)
                
                # Update configuration with custom values
                if "themes" in custom_config:
                    self._update_dataclass(self.themes, custom_config["themes"])
                if "ui" in custom_config:
                    self._update_dataclass(self.ui, custom_config["ui"])
                if "analysis" in custom_config:
                    self._update_dataclass(self.analysis, custom_config["analysis"])
                if "database" in custom_config:
                    self._update_dataclass(self.database, custom_config["database"])
                if "app" in custom_config:
                    self._update_dataclass(self.app, custom_config["app"])
                    
            except Exception as e:
                print(f"Warning: Failed to load custom config: {e}")
    
    def _update_dataclass(self, obj, updates: Dict[str, Any]):
        """Update dataclass with new values"""
        for key, value in updates.items():
            if hasattr(obj, key):
                setattr(obj, key, value)
    
    def save_custom_config(self):
        """Save current configuration to file"""
        config_data = {
            "themes": self._dataclass_to_dict(self.themes),
            "ui": self._dataclass_to_dict(self.ui),
            "analysis": self._dataclass_to_dict(self.analysis),
            "database": self._dataclass_to_dict(self.database),
            "app": self._dataclass_to_dict(self.app)
        }
        
        try:
            with open("app_config.json", "w") as f:
                json.dump(config_data, f, indent=2)
            return True
        except Exception as e:
            print(f"Failed to save config: {e}")
            return False
    
    def _dataclass_to_dict(self, obj) -> Dict[str, Any]:
        """Convert dataclass to dictionary"""
        if hasattr(obj, "__dict__"):
            return {k: v for k, v in obj.__dict__.items() if not k.startswith("_")}
        return {}
    
    def get_color_palette(self, theme: str = "dark") -> Dict[str, str]:
        """Get color palette for specified theme"""
        if theme == "light":
            return {
                "bg": self.themes.light_bg,
                "panel": self.themes.light_panel,
                "card": self.themes.light_card,
                "border": self.themes.light_border,
                "accent": self.themes.light_accent,
                "text": self.themes.light_text,
                "muted": self.themes.light_muted,
                "white": self.themes.white
            }
        else:  # dark theme
            return {
                "bg": self.themes.bg,
                "panel": self.themes.panel,
                "card": self.themes.card,
                "border": self.themes.border,
                "accent": self.themes.accent,
                "accent2": self.themes.accent2,
                "success": self.themes.success,
                "warning": self.themes.warning,
                "danger": self.themes.danger,
                "text": self.themes.text,
                "muted": self.themes.muted,
                "white": self.themes.white,
                "tag_match": self.themes.tag_match,
                "tag_miss": self.themes.tag_miss
            }
    
    def get_font_config(self) -> Dict[str, Any]:
        """Get font configuration"""
        return {
            "family": self.ui.font_family,
            "code_family": self.ui.code_font_family,
            "sizes": {
                "small": 8,
                "medium": 9,
                "large": 11,
                "xlarge": 12,
                "xxlarge": 13,
                "title": 15,
                "header": 16,
                "hero": 20
            }
        }
    
    def is_feature_enabled(self, feature: str) -> bool:
        """Check if a feature is enabled"""
        feature_flags = {
            "user_profiles": self.app.enable_user_profiles,
            "advanced_analytics": self.app.enable_advanced_analytics,
            "export": self.app.enable_export,
            "themes": self.app.enable_themes,
            "caching": self.app.enable_caching,
            "coursera_api": self.app.coursera_api_enabled,
            "udemy_api": self.app.udemy_api_enabled,
            "linkedin_api": self.app.linkedin_api_enabled
        }
        return feature_flags.get(feature, False)
    
    def get_database_config(self) -> Dict[str, Any]:
        """Get database configuration"""
        return {
            "name": self.database.db_name,
            "profiles_file": self.database.profiles_file,
            "cache_file": self.database.cache_file,
            "auto_backup": self.database.auto_backup,
            "backup_interval_hours": self.database.backup_interval_hours,
            "max_backups": self.database.max_backups
        }
    
    def get_window_config(self) -> Dict[str, int]:
        """Get window configuration"""
        return {
            "width": self.ui.window_width,
            "height": self.ui.window_height,
            "min_width": self.ui.min_width,
            "min_height": self.ui.min_height
        }
    
    def get_analysis_config(self) -> Dict[str, Any]:
        """Get analysis configuration"""
        return {
            "high_match_threshold": self.analysis.high_match_threshold,
            "medium_match_threshold": self.analysis.medium_match_threshold,
            "low_match_threshold": self.analysis.low_match_threshold,
            "beginner_weight": self.analysis.beginner_weight,
            "intermediate_weight": self.analysis.intermediate_weight,
            "advanced_weight": self.analysis.advanced_weight,
            "demand_weight": self.analysis.demand_weight,
            "difficulty_weight": self.analysis.difficulty_weight,
            "match_weight": self.analysis.match_weight,
            "base_salary": self.analysis.base_salary,
            "salary_range_multiplier": self.analysis.salary_range_multiplier
        }


# Global configuration instance
config = ConfigManager()

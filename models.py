from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
from enum import Enum
import json
import os
from database import fetch_all_roles, fetch_role_by_name


class SkillLevel(Enum):
    """Skill proficiency levels"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class SkillCategory(Enum):
    """Skill categories for better organization"""
    PROGRAMMING = "programming"
    WEB_DEVELOPMENT = "web_development"
    DATA_SCIENCE = "data_science"
    MACHINE_LEARNING = "machine_learning"
    DEVOPS = "devops"
    DATABASES = "databases"
    CLOUD = "cloud"
    MOBILE = "mobile"
    SOFT_SKILLS = "soft_skills"


@dataclass
class Skill:
    """Enhanced skill model with metadata"""
    name: str
    level: SkillLevel
    category: SkillCategory
    difficulty: int  # 1-10 scale
    time_to_learn_hours: int
    prerequisites: List[str]
    description: str
    industry_demand: int  # 1-10 scale
    average_salary_boost: float  # percentage increase in salary


@dataclass
class UserProfile:
    """User profile with saved assessments"""
    name: str
    email: str
    skills: List[Dict[str, str]]  # [{"name": "python", "level": "intermediate"}]
    target_roles: List[str]
    assessment_history: List[Dict]
    created_at: str
    last_updated: str


@dataclass
class AnalysisResult:
    """Enhanced analysis result with advanced metrics"""
    role_name: str
    required_skills: List[str]
    matching: List[str]
    missing: List[str]
    match_score: float
    match_percent: int
    total_learning_time_hours: int
    difficulty_score: int
    market_demand_score: int
    salary_estimate_range: Tuple[int, int]
    personalized_roadmap: Dict[str, Dict]


class SkillAnalyzer:
    """Main business logic engine"""
    
    def __init__(self):
        self.skills_db = self._load_skills_database()
        self.user_profiles = self._load_user_profiles()
        self.cache = {}
    
    def _load_skills_database(self) -> Dict[str, Skill]:
        """Load enhanced skills database with metadata"""
        skills_data = {
            "python": Skill(
                name="python",
                level=SkillLevel.BEGINNER,
                category=SkillCategory.PROGRAMMING,
                difficulty=3,
                time_to_learn_hours=80,
                prerequisites=[],
                description="High-level programming language for general purpose development",
                industry_demand=9,
                average_salary_boost=15.0
            ),
            "sql": Skill(
                name="sql",
                level=SkillLevel.BEGINNER,
                category=SkillCategory.DATABASES,
                difficulty=4,
                time_to_learn_hours=60,
                prerequisites=[],
                description="Database query language for data manipulation",
                industry_demand=8,
                average_salary_boost=12.0
            ),
            "machine learning": Skill(
                name="machine learning",
                level=SkillLevel.ADVANCED,
                category=SkillCategory.MACHINE_LEARNING,
                difficulty=8,
                time_to_learn_hours=200,
                prerequisites=["python", "statistics", "linear algebra"],
                description="Algorithms and statistical models for pattern recognition",
                industry_demand=9,
                average_salary_boost=25.0
            ),
            "statistics": Skill(
                name="statistics",
                level=SkillLevel.INTERMEDIATE,
                category=SkillCategory.DATA_SCIENCE,
                difficulty=6,
                time_to_learn_hours=120,
                prerequisites=["mathematics"],
                description="Mathematical analysis of data patterns",
                industry_demand=7,
                average_salary_boost=18.0
            ),
            "pandas": Skill(
                name="pandas",
                level=SkillLevel.INTERMEDIATE,
                category=SkillCategory.DATA_SCIENCE,
                difficulty=5,
                time_to_learn_hours=40,
                prerequisites=["python"],
                description="Data manipulation and analysis library",
                industry_demand=8,
                average_salary_boost=10.0
            ),
            "numpy": Skill(
                name="numpy",
                level=SkillLevel.INTERMEDIATE,
                category=SkillCategory.DATA_SCIENCE,
                difficulty=5,
                time_to_learn_hours=30,
                prerequisites=["python"],
                description="Numerical computing library",
                industry_demand=7,
                average_salary_boost=8.0
            ),
            "data visualization": Skill(
                name="data visualization",
                level=SkillLevel.INTERMEDIATE,
                category=SkillCategory.DATA_SCIENCE,
                difficulty=5,
                time_to_learn_hours=50,
                prerequisites=["python", "statistics"],
                description="Creating visual representations of data",
                industry_demand=8,
                average_salary_boost=12.0
            ),
            "django": Skill(
                name="django",
                level=SkillLevel.INTERMEDIATE,
                category=SkillCategory.WEB_DEVELOPMENT,
                difficulty=6,
                time_to_learn_hours=100,
                prerequisites=["python", "html", "css"],
                description="Python web framework for building applications",
                industry_demand=7,
                average_salary_boost=15.0
            ),
            "react": Skill(
                name="react",
                level=SkillLevel.INTERMEDIATE,
                category=SkillCategory.WEB_DEVELOPMENT,
                difficulty=6,
                time_to_learn_hours=80,
                prerequisites=["javascript", "html", "css"],
                description="JavaScript library for building user interfaces",
                industry_demand=9,
                average_salary_boost=20.0
            ),
            "html": Skill(
                name="html",
                level=SkillLevel.BEGINNER,
                category=SkillCategory.WEB_DEVELOPMENT,
                difficulty=2,
                time_to_learn_hours=20,
                prerequisites=[],
                description="Markup language for web pages",
                industry_demand=9,
                average_salary_boost=5.0
            ),
            "css": Skill(
                name="css",
                level=SkillLevel.BEGINNER,
                category=SkillCategory.WEB_DEVELOPMENT,
                difficulty=3,
                time_to_learn_hours=30,
                prerequisites=["html"],
                description="Styling language for web pages",
                industry_demand=8,
                average_salary_boost=5.0
            ),
            "javascript": Skill(
                name="javascript",
                level=SkillLevel.BEGINNER,
                category=SkillCategory.WEB_DEVELOPMENT,
                difficulty=4,
                time_to_learn_hours=60,
                prerequisites=["html", "css"],
                description="Programming language for web interactivity",
                industry_demand=9,
                average_salary_boost=12.0
            ),
            "docker": Skill(
                name="docker",
                level=SkillLevel.INTERMEDIATE,
                category=SkillCategory.DEVOPS,
                difficulty=6,
                time_to_learn_hours=80,
                prerequisites=["linux"],
                description="Container platform for application deployment",
                industry_demand=8,
                average_salary_boost=18.0
            ),
            "kubernetes": Skill(
                name="kubernetes",
                level=SkillLevel.ADVANCED,
                category=SkillCategory.DEVOPS,
                difficulty=8,
                time_to_learn_hours=120,
                prerequisites=["docker", "linux"],
                description="Container orchestration platform",
                industry_demand=8,
                average_salary_boost=22.0
            ),
            "aws": Skill(
                name="aws",
                level=SkillLevel.INTERMEDIATE,
                category=SkillCategory.CLOUD,
                difficulty=7,
                time_to_learn_hours=150,
                prerequisites=["networking", "linux"],
                description="Amazon Web Services cloud platform",
                industry_demand=9,
                average_salary_boost=20.0
            ),
            "git": Skill(
                name="git",
                level=SkillLevel.BEGINNER,
                category=SkillCategory.DEVOPS,
                difficulty=3,
                time_to_learn_hours=20,
                prerequisites=[],
                description="Version control system",
                industry_demand=9,
                average_salary_boost=8.0
            ),
            "linux": Skill(
                name="linux",
                level=SkillLevel.BEGINNER,
                category=SkillCategory.DEVOPS,
                difficulty=4,
                time_to_learn_hours=40,
                prerequisites=[],
                description="Operating system for servers and development",
                industry_demand=8,
                average_salary_boost=10.0
            ),
            "tensorflow": Skill(
                name="tensorflow",
                level=SkillLevel.ADVANCED,
                category=SkillCategory.MACHINE_LEARNING,
                difficulty=8,
                time_to_learn_hours=120,
                prerequisites=["python", "machine learning", "deep learning"],
                description="Machine learning framework",
                industry_demand=8,
                average_salary_boost=20.0
            ),
            "pytorch": Skill(
                name="pytorch",
                level=SkillLevel.ADVANCED,
                category=SkillCategory.MACHINE_LEARNING,
                difficulty=8,
                time_to_learn_hours=120,
                prerequisites=["python", "machine learning", "deep learning"],
                description="Machine learning framework",
                industry_demand=8,
                average_salary_boost=20.0
            ),
            "deep learning": Skill(
                name="deep learning",
                level=SkillLevel.ADVANCED,
                category=SkillCategory.MACHINE_LEARNING,
                difficulty=9,
                time_to_learn_hours=180,
                prerequisites=["python", "machine learning", "linear algebra"],
                description="Neural network-based machine learning",
                industry_demand=9,
                average_salary_boost=25.0
            ),
            "tableau": Skill(
                name="tableau",
                level=SkillLevel.INTERMEDIATE,
                category=SkillCategory.DATA_SCIENCE,
                difficulty=4,
                time_to_learn_hours=40,
                prerequisites=["data visualization"],
                description="Business intelligence and data visualization tool",
                industry_demand=7,
                average_salary_boost=12.0
            ),
            "power bi": Skill(
                name="power bi",
                level=SkillLevel.INTERMEDIATE,
                category=SkillCategory.DATA_SCIENCE,
                difficulty=4,
                time_to_learn_hours=40,
                prerequisites=["data visualization"],
                description="Microsoft business intelligence tool",
                industry_demand=7,
                average_salary_boost=12.0
            ),
            "excel": Skill(
                name="excel",
                level=SkillLevel.BEGINNER,
                category=SkillCategory.DATA_SCIENCE,
                difficulty=2,
                time_to_learn_hours=30,
                prerequisites=[],
                description="Spreadsheet application for data analysis",
                industry_demand=6,
                average_salary_boost=5.0
            ),
            "typescript": Skill(
                name="typescript",
                level=SkillLevel.INTERMEDIATE,
                category=SkillCategory.WEB_DEVELOPMENT,
                difficulty=5,
                time_to_learn_hours=40,
                prerequisites=["javascript"],
                description="Typed superset of JavaScript",
                industry_demand=8,
                average_salary_boost=15.0
            ),
            "apis": Skill(
                name="apis",
                level=SkillLevel.INTERMEDIATE,
                category=SkillCategory.WEB_DEVELOPMENT,
                difficulty=6,
                time_to_learn_hours=80,
                prerequisites=["python", "javascript", "rest"],
                description="Application Programming Interfaces",
                industry_demand=8,
                average_salary_boost=15.0
            ),
            "rest": Skill(
                name="rest",
                level=SkillLevel.INTERMEDIATE,
                category=SkillCategory.WEB_DEVELOPMENT,
                difficulty=5,
                time_to_learn_hours=40,
                prerequisites=["http", "json"],
                description="Representational State Transfer architecture",
                industry_demand=8,
                average_salary_boost=12.0
            ),
            "databases": Skill(
                name="databases",
                level=SkillLevel.INTERMEDIATE,
                category=SkillCategory.DATABASES,
                difficulty=5,
                time_to_learn_hours=80,
                prerequisites=["sql"],
                description="Database management systems",
                industry_demand=8,
                average_salary_boost=12.0
            ),
            "postgresql": Skill(
                name="postgresql",
                level=SkillLevel.INTERMEDIATE,
                category=SkillCategory.DATABASES,
                difficulty=6,
                time_to_learn_hours=60,
                prerequisites=["sql", "databases"],
                description="Open-source relational database",
                industry_demand=8,
                average_salary_boost=15.0
            ),
            "redis": Skill(
                name="redis",
                level=SkillLevel.INTERMEDIATE,
                category=SkillCategory.DATABASES,
                difficulty=6,
                time_to_learn_hours=40,
                prerequisites=["databases"],
                description="In-memory data structure store",
                industry_demand=7,
                average_salary_boost=12.0
            ),
            "mlflow": Skill(
                name="mlflow",
                level=SkillLevel.ADVANCED,
                category=SkillCategory.MACHINE_LEARNING,
                difficulty=7,
                time_to_learn_hours=60,
                prerequisites=["python", "machine learning"],
                description="Machine learning lifecycle management",
                industry_demand=6,
                average_salary_boost=15.0
            ),
            "nlp": Skill(
                name="nlp",
                level=SkillLevel.ADVANCED,
                category=SkillCategory.MACHINE_LEARNING,
                difficulty=8,
                time_to_learn_hours=150,
                prerequisites=["python", "machine learning", "deep learning"],
                description="Natural Language Processing",
                industry_demand=8,
                average_salary_boost=22.0
            ),
            "computer vision": Skill(
                name="computer vision",
                level=SkillLevel.ADVANCED,
                category=SkillCategory.MACHINE_LEARNING,
                difficulty=8,
                time_to_learn_hours=150,
                prerequisites=["python", "machine learning", "deep learning"],
                description="Computer vision and image processing",
                industry_demand=8,
                average_salary_boost=22.0
            ),
            "mathematics": Skill(
                name="mathematics",
                level=SkillLevel.BEGINNER,
                category=SkillCategory.DATA_SCIENCE,
                difficulty=5,
                time_to_learn_hours=100,
                prerequisites=[],
                description="Mathematical foundations for data science",
                industry_demand=6,
                average_salary_boost=10.0
            ),
            "research": Skill(
                name="research",
                level=SkillLevel.ADVANCED,
                category=SkillCategory.SOFT_SKILLS,
                difficulty=7,
                time_to_learn_hours=200,
                prerequisites=["statistics", "mathematics"],
                description="Research methodology and academic writing",
                industry_demand=6,
                average_salary_boost=15.0
            ),
            "responsive design": Skill(
                name="responsive design",
                level=SkillLevel.INTERMEDIATE,
                category=SkillCategory.WEB_DEVELOPMENT,
                difficulty=4,
                time_to_learn_hours=30,
                prerequisites=["html", "css"],
                description="Design approach for multiple screen sizes",
                industry_demand=8,
                average_salary_boost=8.0
            ),
            "bash": Skill(
                name="bash",
                level=SkillLevel.BEGINNER,
                category=SkillCategory.DEVOPS,
                difficulty=3,
                time_to_learn_hours=30,
                prerequisites=["linux"],
                description="Unix shell and scripting",
                industry_demand=7,
                average_salary_boost=8.0
            ),
            "terraform": Skill(
                name="terraform",
                level=SkillLevel.INTERMEDIATE,
                category=SkillCategory.DEVOPS,
                difficulty=6,
                time_to_learn_hours=80,
                prerequisites=["aws", "cloud"],
                description="Infrastructure as Code tool",
                industry_demand=8,
                average_salary_boost=18.0
            ),
            "ci/cd": Skill(
                name="ci/cd",
                level=SkillLevel.INTERMEDIATE,
                category=SkillCategory.DEVOPS,
                difficulty=6,
                time_to_learn_hours=60,
                prerequisites=["git", "docker"],
                description="Continuous Integration/Continuous Deployment",
                industry_demand=8,
                average_salary_boost=15.0
            )
        }
        return skills_data
    
    def _load_user_profiles(self) -> Dict[str, UserProfile]:
        """Load saved user profiles from file"""
        try:
            if os.path.exists("user_profiles.json"):
                with open("user_profiles.json", "r") as f:
                    data = json.load(f)
                    return {email: self._dict_to_profile(profile) for email, profile in data.items()}
        except Exception:
            pass
        return {}
    
    def _dict_to_profile(self, data: dict) -> UserProfile:
        """Convert dict to UserProfile"""
        return UserProfile(
            name=data["name"],
            email=data["email"],
            skills=data["skills"],
            target_roles=data["target_roles"],
            assessment_history=data["assessment_history"],
            created_at=data["created_at"],
            last_updated=data["last_updated"]
        )
    
    def parse_student_skills(self, raw_input: str) -> List[str]:
        """Convert raw comma-separated skill string → clean lowercase list."""
        if not raw_input.strip():
            return []
        return [s.strip().lower() for s in raw_input.split(",") if s.strip()]
    
    def analyze_skills_against_role(self, student_skills: List[str], role_name: str) -> Optional[AnalysisResult]:
        """Analyze student skills against a specific role with enhanced metrics"""
        role = fetch_role_by_name(role_name)
        if not role:
            return None
        
        required = set(role["required_skills"])
        student = set(student_skills)
        
        matching = sorted(required & student)
        missing = sorted(required - student)
        
        total = len(required)
        match_score = len(matching) / total if total > 0 else 0.0
        match_percent = round(match_score * 100)
        
        # Calculate advanced metrics
        total_learning_time = sum(
            self.skills_db[skill].time_to_learn_hours 
            for skill in missing if skill in self.skills_db
        )
        
        difficulty_score = sum(
            self.skills_db[skill].difficulty 
            for skill in missing if skill in self.skills_db
        ) / len(missing) if missing else 0
        
        market_demand_score = sum(
            self.skills_db[skill].industry_demand 
            for skill in required if skill in self.skills_db
        ) / len(required) if required else 0
        
        # Calculate salary estimate based on skills
        base_salary = 60000  # Base entry-level salary
        salary_boost = sum(
            self.skills_db[skill].average_salary_boost 
            for skill in matching if skill in self.skills_db
        )
        estimated_salary = int(base_salary * (1 + salary_boost / 100))
        salary_range = (int(estimated_salary * 0.8), int(estimated_salary * 1.2))
        
        # Generate personalized roadmap
        personalized_roadmap = self._generate_personalized_roadmap(missing, student_skills)
        
        return AnalysisResult(
            role_name=role["role_name"],
            required_skills=sorted(role["required_skills"]),
            matching=matching,
            missing=missing,
            match_score=match_score,
            match_percent=match_percent,
            total_learning_time_hours=total_learning_time,
            difficulty_score=int(difficulty_score),
            market_demand_score=int(market_demand_score),
            salary_estimate_range=salary_range,
            personalized_roadmap=personalized_roadmap
        )
    
    def find_best_match(self, student_skills: List[str]) -> Optional[AnalysisResult]:
        """Find the best matching role for student skills"""
        roles = fetch_all_roles()
        if not roles:
            return None
        
        results = []
        for role in roles:
            result = self.analyze_skills_against_role(student_skills, role["role_name"])
            if result:
                results.append(result)
        
        if not results:
            return None
        
        # Sort by match score, then by market demand
        best = max(results, key=lambda r: (r.match_score, r.market_demand_score))
        return best
    
    def analyze_all_roles(self, student_skills: List[str]) -> List[AnalysisResult]:
        """Analyze student skills against all roles"""
        roles = fetch_all_roles()
        results = []
        
        for role in roles:
            result = self.analyze_skills_against_role(student_skills, role["role_name"])
            if result:
                results.append(result)
        
        return sorted(results, key=lambda r: r.match_score, reverse=True)
    
    def _generate_personalized_roadmap(self, missing_skills: List[str], current_skills: List[str]) -> Dict[str, Dict]:
        """Generate personalized learning roadmap based on dependencies"""
        roadmap = {}
        
        # Sort skills by difficulty and prerequisites
        sorted_skills = sorted(
            [skill for skill in missing_skills if skill in self.skills_db],
            key=lambda s: (self.skills_db[s].difficulty, len(self.skills_db[s].prerequisites))
        )
        
        for skill in sorted_skills:
            skill_info = self.skills_db[skill]
            roadmap[skill] = {
                "difficulty": skill_info.difficulty,
                "time_hours": skill_info.time_to_learn_hours,
                "category": skill_info.category.value,
                "prerequisites": skill_info.prerequisites,
                "description": skill_info.description,
                "industry_demand": skill_info.industry_demand,
                "salary_boost": skill_info.average_salary_boost,
                "learning_order": self._calculate_learning_order(skill, current_skills, missing_skills)
            }
        
        return roadmap
    
    def _calculate_learning_order(self, skill: str, current_skills: List[str], missing_skills: List[str]) -> int:
        """Calculate optimal learning order based on prerequisites"""
        if skill not in self.skills_db:
            return 1
        
        prerequisites = self.skills_db[skill].prerequisites
        missing_prereqs = [p for p in prerequisites if p not in current_skills and p in missing_skills]
        
        # Return 1 + max order of missing prerequisites
        if missing_prereqs:
            return 1 + max(self._calculate_learning_order(p, current_skills, missing_skills) for p in missing_prereqs)
        return 1
    
    def save_user_profile(self, profile: UserProfile) -> bool:
        """Save user profile to file"""
        try:
            self.user_profiles[profile.email] = profile
            data = {email: self._profile_to_dict(profile) for email, profile in self.user_profiles.items()}
            
            with open("user_profiles.json", "w") as f:
                json.dump(data, f, indent=2)
            return True
        except Exception:
            return False
    
    def _profile_to_dict(self, profile: UserProfile) -> dict:
        """Convert UserProfile to dict for JSON serialization"""
        return {
            "name": profile.name,
            "email": profile.email,
            "skills": profile.skills,
            "target_roles": profile.target_roles,
            "assessment_history": profile.assessment_history,
            "created_at": profile.created_at,
            "last_updated": profile.last_updated
        }
    
    def get_user_profile(self, email: str) -> Optional[UserProfile]:
        """Get user profile by email"""
        return self.user_profiles.get(email)
    
    def get_skill_suggestions(self, partial_skill: str) -> List[str]:
        """Get skill suggestions based on partial input"""
        partial = partial_skill.lower()
        suggestions = [
            skill for skill in self.skills_db.keys()
            if partial in skill
        ]
        return suggestions[:10]  # Limit to 10 suggestions
    
    def get_skills_by_category(self, category: SkillCategory) -> List[Skill]:
        """Get all skills in a specific category"""
        return [skill for skill in self.skills_db.values() if skill.category == category]
    
    def get_learning_path_estimate(self, skills: List[str]) -> Dict[str, int]:
        """Get learning time estimates by difficulty level"""
        beginner_time = sum(
            self.skills_db[skill].time_to_learn_hours 
            for skill in skills if skill in self.skills_db and self.skills_db[skill].difficulty <= 3
        )
        intermediate_time = sum(
            self.skills_db[skill].time_to_learn_hours 
            for skill in skills if skill in self.skills_db and 4 <= self.skills_db[skill].difficulty <= 6
        )
        advanced_time = sum(
            self.skills_db[skill].time_to_learn_hours 
            for skill in skills if skill in self.skills_db and self.skills_db[skill].difficulty >= 7
        )
        
        return {
            "beginner": beginner_time,
            "intermediate": intermediate_time,
            "advanced": advanced_time,
            "total": beginner_time + intermediate_time + advanced_time
        }

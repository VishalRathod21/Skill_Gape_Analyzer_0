import tkinter as tk
from tkinter import messagebox
from datetime import datetime
from typing import List, Optional, Dict, Any
import json

from models import SkillAnalyzer, UserProfile, SkillLevel, AnalysisResult
from database import setup_database, fetch_all_roles


class SkillGapController:
    """Controller for the Skill Gap Analyzer application"""
    
    def __init__(self):
        self.analyzer = SkillAnalyzer()
        self.current_user: Optional[UserProfile] = None
        self.last_analysis: Optional[AnalysisResult] = None
        self.all_analysis_results: List[AnalysisResult] = []
        
        # Initialize database
        try:
            setup_database()
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to initialize database: {e}")
    
    def analyze_skills(self, name: str, raw_skills: str, target_role: str = None) -> bool:
        """Analyze student skills and update results"""
        try:
            # Parse skills
            skills = self.analyzer.parse_student_skills(raw_skills)
            if not skills:
                messagebox.showwarning("Invalid Input", "No valid skills detected. Use comma-separated values.")
                return False
            
            # Analyze based on target role selection
            if target_role and target_role != "Auto-detect Best Match":
                self.last_analysis = self.analyzer.analyze_skills_against_role(skills, target_role)
            else:
                self.last_analysis = self.analyzer.find_best_match(skills)
            
            if not self.last_analysis:
                messagebox.showerror("Analysis Error", "No job roles found in database.")
                return False
            
            # Get all roles analysis
            self.all_analysis_results = self.analyzer.analyze_all_roles(skills)
            
            # Save to user profile if logged in
            if self.current_user:
                self._save_assessment_to_history(name, skills, target_role)
            
            return True
            
        except Exception as e:
            messagebox.showerror("Analysis Error", f"Failed to analyze skills: {e}")
            return False
    
    def get_last_analysis(self) -> Optional[AnalysisResult]:
        """Get the most recent analysis result"""
        return self.last_analysis
    
    def get_all_analysis_results(self) -> List[AnalysisResult]:
        """Get all analysis results for current skills"""
        return self.all_analysis_results
    
    def get_available_roles(self) -> List[str]:
        """Get list of available job roles"""
        try:
            roles = fetch_all_roles()
            return ["Auto-detect Best Match"] + [role["role_name"] for role in roles]
        except Exception:
            return ["Auto-detect Best Match"]
    
    def get_skill_suggestions(self, partial_skill: str) -> List[str]:
        """Get skill suggestions for autocomplete"""
        return self.analyzer.get_skill_suggestions(partial_skill)
    
    def get_enhanced_roadmap(self, missing_skills: List[str]) -> Dict[str, Dict]:
        """Get enhanced roadmap with skill metadata"""
        return self.analyzer._generate_personalized_roadmap(missing_skills, [])
    
    def get_learning_time_estimate(self, skills: List[str]) -> Dict[str, int]:
        """Get learning time estimates by difficulty level"""
        return self.analyzer.get_learning_path_estimate(skills)
    
    def get_salary_estimate(self, role_name: str) -> Optional[tuple]:
        """Get salary estimate for a role"""
        if self.last_analysis and self.last_analysis.role_name == role_name:
            return self.last_analysis.salary_estimate_range
        return None
    
    def get_difficulty_score(self, role_name: str) -> Optional[int]:
        """Get difficulty score for a role"""
        if self.last_analysis and self.last_analysis.role_name == role_name:
            return self.last_analysis.difficulty_score
        return None
    
    def get_market_demand_score(self, role_name: str) -> Optional[int]:
        """Get market demand score for a role"""
        if self.last_analysis and self.last_analysis.role_name == role_name:
            return self.last_analysis.market_demand_score
        return None
    
    def create_user_profile(self, name: str, email: str, skills: List[str], 
                           target_roles: List[str] = None) -> bool:
        """Create a new user profile"""
        try:
            profile = UserProfile(
                name=name,
                email=email,
                skills=[{"name": skill, "level": SkillLevel.BEGINNER.value} for skill in skills],
                target_roles=target_roles or [],
                assessment_history=[],
                created_at=datetime.now().isoformat(),
                last_updated=datetime.now().isoformat()
            )
            
            success = self.analyzer.save_user_profile(profile)
            if success:
                self.current_user = profile
                messagebox.showinfo("Success", f"Profile created for {name}")
            else:
                messagebox.showerror("Error", "Failed to create profile")
            
            return success
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create profile: {e}")
            return False
    
    def login_user(self, email: str) -> bool:
        """Login user by email"""
        try:
            profile = self.analyzer.get_user_profile(email)
            if profile:
                self.current_user = profile
                messagebox.showinfo("Success", f"Welcome back, {profile.name}!")
                return True
            else:
                messagebox.showwarning("Login Failed", "No profile found with this email")
                return False
        except Exception as e:
            messagebox.showerror("Error", f"Login failed: {e}")
            return False
    
    def logout_user(self):
        """Logout current user"""
        self.current_user = None
    
    def get_current_user(self) -> Optional[UserProfile]:
        """Get current logged-in user"""
        return self.current_user
    
    def update_user_skills(self, skills: List[Dict[str, str]]) -> bool:
        """Update current user's skills"""
        if not self.current_user:
            return False
        
        try:
            self.current_user.skills = skills
            self.current_user.last_updated = datetime.now().isoformat()
            return self.analyzer.save_user_profile(self.current_user)
        except Exception:
            return False
    
    def get_user_assessment_history(self) -> List[Dict]:
        """Get current user's assessment history"""
        if not self.current_user:
            return []
        return self.current_user.assessment_history
    
    def _save_assessment_to_history(self, name: str, skills: List[str], target_role: str):
        """Save assessment to user history"""
        if not self.current_user:
            return
        
        assessment = {
            "timestamp": datetime.now().isoformat(),
            "name": name,
            "skills": skills,
            "target_role": target_role,
            "best_match": self.last_analysis.role_name if self.last_analysis else None,
            "match_percentage": self.last_analysis.match_percent if self.last_analysis else 0
        }
        
        self.current_user.assessment_history.append(assessment)
        self.current_user.last_updated = datetime.now().isoformat()
        self.analyzer.save_user_profile(self.current_user)
    
    def export_analysis_results(self, filename: str = None) -> bool:
        """Export analysis results to JSON file"""
        if not self.last_analysis:
            messagebox.showwarning("No Data", "No analysis results to export")
            return False
        
        try:
            if not filename:
                filename = f"skill_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            export_data = {
                "analysis_date": datetime.now().isoformat(),
                "user_name": self.current_user.name if self.current_user else "Guest",
                "results": {
                    "role_name": self.last_analysis.role_name,
                    "match_percentage": self.last_analysis.match_percent,
                    "matching_skills": self.last_analysis.matching,
                    "missing_skills": self.last_analysis.missing,
                    "total_learning_time_hours": self.last_analysis.total_learning_time_hours,
                    "difficulty_score": self.last_analysis.difficulty_score,
                    "market_demand_score": self.last_analysis.market_demand_score,
                    "salary_estimate_range": self.last_analysis.salary_estimate_range,
                    "personalized_roadmap": self.last_analysis.personalized_roadmap
                },
                "all_roles_analysis": [
                    {
                        "role_name": result.role_name,
                        "match_percentage": result.match_percent,
                        "matching_skills": result.matching,
                        "missing_skills": result.missing
                    }
                    for result in self.all_analysis_results
                ]
            }
            
            with open(filename, "w") as f:
                json.dump(export_data, f, indent=2)
            
            messagebox.showinfo("Export Success", f"Results exported to {filename}")
            return True
            
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export results: {e}")
            return False
    
    def get_statistics_overview(self) -> Dict[str, Any]:
        """Get overview statistics for dashboard"""
        if not self.all_analysis_results:
            return {}
        
        total_roles = len(self.all_analysis_results)
        ready_roles = len([r for r in self.all_analysis_results if len(r.missing) == 0])
        avg_match_percent = sum(r.match_percent for r in self.all_analysis_results) / total_roles
        
        # Get skill distribution
        all_required_skills = []
        for result in self.all_analysis_results:
            all_required_skills.extend(result.required_skills)
        
        skill_frequency = {}
        for skill in all_required_skills:
            skill_frequency[skill] = skill_frequency.get(skill, 0) + 1
        
        # Sort by frequency
        most_common_skills = sorted(skill_frequency.items(), key=lambda x: x[1], reverse=True)[:10]
        
        return {
            "total_roles_analyzed": total_roles,
            "job_ready_roles": ready_roles,
            "readiness_percentage": round((ready_roles / total_roles) * 100),
            "average_match_percentage": round(avg_match_percent),
            "most_common_skills": most_common_skills,
            "total_missing_skills": sum(len(r.missing) for r in self.all_analysis_results),
            "total_matching_skills": sum(len(r.matching) for r in self.all_analysis_results)
        }
    
    def clear_cache(self):
        """Clear analysis cache"""
        self.last_analysis = None
        self.all_analysis_results = []
    
    def validate_skill_input(self, skill_input: str) -> List[str]:
        """Validate and normalize skill input"""
        skills = self.analyzer.parse_student_skills(skill_input)
        
        # Check for valid skills
        valid_skills = []
        invalid_skills = []
        
        for skill in skills:
            if skill in self.analyzer.skills_db:
                valid_skills.append(skill)
            else:
                invalid_skills.append(skill)
        
        if invalid_skills:
            messagebox.showwarning(
                "Unknown Skills", 
                f"The following skills were not recognized: {', '.join(invalid_skills)}\n"
                f"They will not be included in the analysis."
            )
        
        return valid_skills

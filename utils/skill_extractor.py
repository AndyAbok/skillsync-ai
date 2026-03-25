"""
Skill Extractor - Using TF-IDF and Custom Rules
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict
import nltk
import re


try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

# Newer NLTK versions may rely on `punkt_tab` for sentence/word tokenization.
# Ensure it's available to avoid runtime `LookupError: punkt_tab not found`.
try:
    nltk.data.find('tokenizers/punkt_tab/english')
except LookupError:
    nltk.download('punkt_tab')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')


class SkillExtractor:
    def __init__(self):
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        
        #this is not extensive.
        self.skill_database = self._build_skill_database()
        
        # TF-IDF vectorizer for semantic similarity
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        )
        
    def _build_skill_database(self) -> Dict[str, List[str]]:
        """Build a comprehensive skill database"""
        return {
            "programming_languages": [
                "python", "java", "javascript", "typescript", "c++", "c#", 
                "ruby", "php", "swift", "kotlin", "go", "rust", "scala",
                "r", "matlab", "sql", "html", "css", "bash", "powershell"
            ],
            "frameworks_libraries": [
                "react", "angular", "vue", "django", "flask", "spring", 
                "express", "rails", "laravel", "asp.net", "tensorflow", 
                "pytorch", "scikit-learn", "pandas", "numpy", "jquery",
                "bootstrap", "tailwind", "fastapi", "graphql", "redux"
            ],
            "databases": [
                "postgresql", "mysql", "mongodb", "redis", "sqlite", 
                "oracle", "mariadb", "cassandra", "dynamodb", "elasticsearch",
                "firebase", "neo4j"
            ],
            "cloud_devops": [
                "aws", "azure", "gcp", "docker", "kubernetes", "jenkins",
                "git", "github", "gitlab", "ci/cd", "terraform", "ansible",
                "linux", "nginx", "apache"
            ],
            "data_science": [
                "machine learning", "deep learning", "nlp", "computer vision",
                "data analysis", "data visualization", "statistics", "a/b testing",
                "tableau", "power bi", "excel", "spark", "hadoop"
            ],
            "soft_skills": [
                "communication", "teamwork", "leadership", "problem solving",
                "critical thinking", "project management", "agile", "scrum",
                "time management", "adaptability", "creativity", "presentation"
            ]
        }
    
    def extract_skills(self, text: str) -> Dict[str, List[str]]:
        """Extract skills using multiple techniques"""
        
        text_lower = text.lower()
        #we will extract skills using three methods.
        #1.Direct keyword matching.
        #2.Context-aware extraction using TF-IDF.
        #3.Extract project technologies from patterns.

        direct_matches = self._keyword_matching(text_lower)       
        context_skills = self._context_aware_extraction(text)       
        project_tech = self._extract_project_technologies(text_lower)
        
        #Combine and deduplicate
        all_skills = {
            "hard_skills": [],
            "tools": [],
            "soft_skills": []
        }
        
        #Merge results
        for category, skills in direct_matches.items():
            all_skills[category].extend(skills)
        
        for category, skills in context_skills.items():
            all_skills[category].extend(skills)
            
        for category, skills in project_tech.items():
            all_skills[category].extend(skills)
        
        #Deduplicate and clean
        for category in all_skills:
            all_skills[category] = list(set(all_skills[category]))[:15]  # Limit to top 15
        
        #Add default skills if none found
        if not any(all_skills.values()):
            all_skills["hard_skills"] = ["Software Development", "Programming"]
            all_skills["tools"] = ["Python", "Git"]
            all_skills["soft_skills"] = ["Problem Solving", "Team Collaboration"]
        
        return all_skills
    
    
    def _keyword_matching(self, text: str) -> Dict[str, List[str]]:
        """Direct keyword matching from skill database"""
        
        matches = {
            "hard_skills": [],
            "tools": [],
            "soft_skills": []
        }
        
        #Map categories to skill types
        category_mapping = {
            "programming_languages": "tools",
            "frameworks_libraries": "tools",
            "databases": "tools",
            "cloud_devops": "tools",
            "data_science": "hard_skills",
            "soft_skills": "soft_skills"
        }
        
        for category, skills in self.skill_database.items():
            target_category = category_mapping.get(category, "hard_skills")
            
            for skill in skills:
                #Check for exact match or as part of phrase
                if skill in text:
                    matches[target_category].append(skill.title())
                #Check for plural forms
                elif skill + "s" in text:
                    matches[target_category].append(skill.title())
        
        return matches
    
    def _context_aware_extraction(self, text: str) -> Dict[str, List[str]]:
        """Use TF-IDF and similarity to extract context-relevant skills"""
        
        #Tokenize and lemmatize
        tokens = word_tokenize(text.lower())
        lemmatized = [self.lemmatizer.lemmatize(token) for token in tokens 
                     if token.isalpha() and token not in self.stop_words]
        
        #Create TF-IDF vectors for skill phrases
        skill_phrases = []
        for category, skills in self.skill_database.items():
            skill_phrases.extend(skills)
        
        #Add common project-related terms
        project_terms = ["developed", "built", "created", "implemented", 
                        "designed", "architected", "deployed"]
        skill_phrases.extend(project_terms)
        
        #Vectorize
        try:
            all_texts = [text] + skill_phrases
            tfidf_matrix = self.vectorizer.fit_transform(all_texts)
            
            #Calculate similarity between input text and skill phrases
            similarities = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:])[0]
            
            #Find most similar skills
            top_indices = similarities.argsort()[-10:][::-1]
            
            context_matches = {
                "hard_skills": [],
                "tools": [],
                "soft_skills": []
            }
            
            for idx in top_indices:
                if similarities[idx] > 0.1:  
                    skill = skill_phrases[idx]
                    #Categorize the skill
                    categorized = False
                    for category, skills in self.skill_database.items():
                        if skill in skills:
                            if category == "soft_skills":
                                context_matches["soft_skills"].append(skill.title())
                            else:
                                context_matches["tools"].append(skill.title())
                            categorized = True
                            break
                    
                    if not categorized and similarities[idx] > 0.3:
                        context_matches["hard_skills"].append(skill.title())
            
            return context_matches
            
        except Exception as e:
            print(f"Context extraction error: {e}")
            return {"hard_skills": [], "tools": [], "soft_skills": []}
    

    def _extract_project_technologies(self, text: str) -> Dict[str, List[str]]:
        """Extract technologies mentioned in project contexts"""
        
        project_patterns = [
            r'(?:using|with|in|built with|developed using)\s+([a-zA-Z0-9#+\s]+?)(?:\.|,|and|for|to)',
            r'(?:stack|tech stack|technologies?)\s*(?::|is|are|includes?)\s*([^\.]+)',
            r'(?:project|application|system|tool)\s+(?:used|utilized|employed)\s+([^\.]+)'
        ]
        
        technologies = []
        
        for pattern in project_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                #Split on common separators
                techs = re.split(r',|\sand\s', match)
                technologies.extend([t.strip() for t in techs if len(t.strip()) > 2])
        
        #Filter and clean technologies
        filtered_techs = []
        for tech in technologies:
            tech_lower = tech.lower()
            #Check if it matches known skills
            for category, skills in self.skill_database.items():
                for skill in skills:
                    if skill in tech_lower or tech_lower in skill:
                        filtered_techs.append(skill.title())
                        break
        
        return {"tools": list(set(filtered_techs)), "hard_skills": [], "soft_skills": []}
    
    def calculate_skill_similarity(self, user_skills: List[str], job_skills: List[str]) -> float:
        """Calculate similarity between user skills and job requirements"""
        
        if not user_skills or not job_skills:
            return 0.0
        
        #Convert to sets for comparison
        user_set = {s.lower() for s in user_skills}
        job_set = {s.lower() for s in job_skills}
        
        #Calculate Jaccard similarity
        intersection = len(user_set.intersection(job_set))
        union = len(user_set.union(job_set))
        
        return intersection / union if union > 0 else 0.0
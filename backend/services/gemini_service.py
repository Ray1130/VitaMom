"""
Google Gemini API Integration Service
Enhances explanations and recommendations with AI-powered insights
"""

import logging
import os
from typing import List, Optional, Dict, Any
import httpx
import json
from pathlib import Path

logger = logging.getLogger(__name__)

class GeminiService:
    """Service for Google Gemini API integration"""
    
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "")
        self.model = os.getenv("GEMINI_MODEL", "gemini-pro")
        self.enabled = bool(self.api_key) and self.api_key != ""
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models"
        self.clinical_prompt = self._load_clinical_prompt()
        
        if self.enabled:
            logger.info(f"✓ Gemini API enabled with model: {self.model}")
        else:
            logger.info("⚠️ Gemini API not configured (optional)")
    
    def _load_clinical_prompt(self) -> str:
        """Load clinical decision support prompt from file"""
        try:
            prompt_path = Path(__file__).parent.parent / "ai" / "clinical_prompt.md"
            if prompt_path.exists():
                with open(prompt_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    logger.info("✓ Clinical prompt loaded successfully")
                    return content
            else:
                logger.warning(f"Clinical prompt file not found at {prompt_path}")
                return self._get_default_prompt()
        except Exception as e:
            logger.error(f"Error loading clinical prompt: {str(e)}")
            return self._get_default_prompt()
    
    def _get_default_prompt(self) -> str:
        """Fallback default prompt"""
        return """
You are a clinical decision support system specialized in maternal health triage.

Patient information:
- Pregnancy status: pregnant
- Symptoms: {symptoms_list}

Provide clinical analysis and recommendations for maternal health.
"""
    
    async def enhance_recommendations(
        self,
        risk_score: float,
        symptoms: List[str],
        current_recommendations: List[str],
        mother_context: Optional[Dict[str, Any]] = None
    ) -> List[str]:
        """
        Use Gemini to enhance health recommendations
        
        Args:
            risk_score: Risk probability (0-1)
            symptoms: List of detected symptoms
            current_recommendations: Initial recommendations from rules
            mother_context: Additional context (age, weeks pregnant, etc)
        
        Returns:
            Enhanced recommendations list
        """
        if not self.enabled:
            return current_recommendations
        
        try:
            risk_level = self._get_risk_level(risk_score)
            
            prompt = self._build_enhancement_prompt(
                risk_level=risk_level,
                symptoms=symptoms,
                recommendations=current_recommendations,
                mother_context=mother_context
            )
            
            response = await self._call_gemini(prompt)
            enhanced = self._parse_recommendations_response(response)
            
            if enhanced:
                logger.info("✓ Recommendations enhanced with Gemini")
                return enhanced
            else:
                logger.warning("Could not parse Gemini response, using original")
                return current_recommendations
                
        except Exception as e:
            logger.error(f"Error enhancing recommendations: {str(e)}")
            return current_recommendations
    
    async def enhance_explanation(
        self,
        risk_score: float,
        symptoms: List[str],
        shap_explanation: Dict[str, Any],
        mother_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Use Gemini to enhance clinical explanation
        
        Args:
            risk_score: Risk probability (0-1)
            symptoms: List of detected symptoms
            shap_explanation: Original SHAP explanation
            mother_context: Additional context
        
        Returns:
            Enhanced explanation dict
        """
        if not self.enabled:
            return shap_explanation
        
        try:
            risk_level = self._get_risk_level(risk_score)
            
            prompt = self._build_explanation_prompt(
                risk_level=risk_level,
                symptoms=symptoms,
                shap_data=shap_explanation,
                mother_context=mother_context
            )
            
            response = await self._call_gemini(prompt)
            enhanced_explanation = self._parse_clinical_response(response)
            
            if enhanced_explanation:
                logger.info("✓ Explanation enhanced with Gemini")
                # Merge with original
                shap_explanation['summary'] = enhanced_explanation.get(
                    'summary', 
                    shap_explanation.get('summary')
                )
                shap_explanation['clinical_analysis'] = enhanced_explanation.get(
                    'clinical_analysis',
                    ''
                )
                return shap_explanation
            else:
                return shap_explanation
                
        except Exception as e:
            logger.error(f"Error enhancing explanation: {str(e)}")
            return shap_explanation
    
    def _build_enhancement_prompt(
        self,
        risk_level: str,
        symptoms: List[str],
        recommendations: List[str],
        mother_context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Build prompt for recommendation enhancement"""
        
        context_str = ""
        if mother_context:
            context_str = f"""
Additional context:
- Age: {mother_context.get('age', 'Unknown')} years old
- Weeks pregnant: {mother_context.get('weeks_pregnant', 'Unknown')} weeks
- Previous complications: {mother_context.get('previous_complications', 'No')}
- Distance to clinic: {mother_context.get('distance_to_clinic', 'Unknown')} km
"""
        
        prompt = f"""
You are a pregnancy health advisor. A pregnant woman has been assessed and the following information is available:

Risk Level: {risk_level}
Detected Symptoms: {', '.join(symptoms)}
{context_str}

These are the current recommendations:
{chr(10).join([f'- {rec}' for rec in recommendations])}

Please enhance these recommendations with:
1. More specific, actionable steps
2. Timeline (when to seek help, when to call)
3. Warning signs to watch for
4. Self-care measures that are safe during pregnancy

Format your response as a numbered list of recommendations, each practical and culturally appropriate for a low-resource setting in Vietnam.

Provide ONLY the enhanced recommendations list, no other text.
"""
        return prompt
    
    def _build_explanation_prompt(
        self,
        risk_level: str,
        symptoms: List[str],
        shap_data: Dict[str, Any],
        mother_context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Build targeted prompt for explanation enhancement using clinical template"""
        
        # Start with base clinical context
        base_prompt = """# Clinical Decision Support Prompt for VitaMom System

You are a clinical decision support system specialized in maternal health triage for the VitaMom pregnancy monitoring application.

## Patient Information
- Pregnancy status: pregnant
- Gestational age: {weeks_pregnant} weeks (if available)
- Age: {age} years (if available)
- Previous complications: {previous_complications}
- Symptoms: {symptoms_list}
- Risk score: {risk_score} (0-1 scale from AI model)

## Your Tasks

### 1. Clinical Risk Assessment
- Classify risk level: LOW / MODERATE / HIGH / EMERGENCY
- Justify briefly based on symptom combinations and maternal health context
- Consider gestational age and pregnancy-specific risks

### 2. Differential Diagnosis (Prioritized)
- List top 3–5 possible pregnancy-related conditions
- Rank by severity (most dangerous first)
- Include both obstetric and general medical conditions
- Focus on conditions relevant to pregnant women

### 3. Red Flag Identification
- Explicitly identify which symptoms are life-threatening in pregnancy context
- Explain why each red flag is concerning for pregnant women
- Flag any symptom combinations that indicate immediate danger

### 4. Immediate Actions (CRITICAL)
Provide clear, step-by-step instructions for what to do BEFORE reaching a hospital.
Include:
- **Body positioning**: (e.g., lie on left side for pregnant women, elevate legs if hypotensive)
- **What to avoid**: (e.g., no oral intake if vomiting, minimize movement if bleeding)
- **Hydration guidance**: (oral rehydration vs. IV consideration)
- **Bleeding management**: (if present - pressure, positioning)
- **Pain management**: (safe options for pregnant women)
- **Fetal monitoring**: (kick counting, fetal movement awareness)
- **When to call emergency services**: (specific timeframes)
- **CHW instructions**: (what the community health worker should do immediately)

### 5. Medical Reasoning
- Explain briefly why these actions are necessary for pregnant women
- Include pregnancy-specific considerations (fetal well-being, placental health, etc.)

## Pregnancy-Specific Rules
- **If bleeding + abdominal pain** → SUSPECT placental abruption, ectopic pregnancy, or miscarriage
- **If dizziness + bleeding** → CONSIDER hemorrhagic shock, severe anemia
- **If fever + abdominal pain** → SUSPECT chorioamnionitis, appendicitis, or UTI
- **If headache + visual changes** → CONSIDER preeclampsia/eclampsia
- **If swelling + hypertension symptoms** → SUSPECT preeclampsia
- **If vomiting + dehydration signs** → CONSIDER hyperemesis gravidarum
- **If multiple red flags** → MUST classify as EMERGENCY
- **Gestational age consideration**: First trimester vs. third trimester risks differ
- **Previous complications**: History increases current risk assessment

"""
        
        # Add relevant symptom-specific guidance
        symptom_sections = self._get_relevant_symptom_sections(symptoms)
        if symptom_sections:
            base_prompt += "\n## Symptom-Specific Guidance & Temporary Solutions\n\n" + symptom_sections
        
        # Replace placeholders with actual data
        base_prompt = base_prompt.replace("{symptoms_list}", ', '.join(symptoms) if symptoms else 'none')
        base_prompt = base_prompt.replace("{risk_score}", f"{shap_data.get('prediction', {}).get('risk_score', 0.5):.2f}")
        
        if mother_context:
            base_prompt = base_prompt.replace("{weeks_pregnant}", str(mother_context.get('weeks_pregnant', 'Unknown')))
            base_prompt = base_prompt.replace("{age}", str(mother_context.get('age', 'Unknown')))
            base_prompt = base_prompt.replace("{previous_complications}", 'Yes' if mother_context.get('previous_complications') else 'No')
        else:
            base_prompt = base_prompt.replace("{weeks_pregnant}", "Unknown")
            base_prompt = base_prompt.replace("{age}", "Unknown")
            base_prompt = base_prompt.replace("{previous_complications}", "Unknown")
        
        return base_prompt
    
    def _get_relevant_symptom_sections(self, symptoms: List[str]) -> str:
        """Extract relevant symptom sections from clinical prompt based on detected symptoms"""
        if not symptoms:
            return ""
        
        # Map symptom names to section headers in the prompt
        symptom_mapping = {
            'bleeding': 'BLEEDING (Vaginal)',
            'dizziness': 'DIZZINESS (Lightheadedness, Vertigo)',
            'fever': 'FEVER (Temperature >37.5°C)',
            'abdominal_pain': 'ABDOMINAL PAIN',
            'headache': 'SEVERE HEADACHE',
            'vomiting': 'VOMITING (Persistent)',
            'swelling': 'SWELLING (Edema)',
            'fatigue': 'FATIGUE (Extreme Tiredness)'
        }
        
        try:
            with open(Path(__file__).parent.parent / "ai" / "clinical_prompt.md", 'r', encoding='utf-8') as f:
                content = f.read()
            
            sections = []
            lines = content.split('\n')
            current_section = ""
            in_relevant_section = False
            
            for line in lines:
                # Check if this line starts a symptom section
                for symptom, header in symptom_mapping.items():
                    if symptom in symptoms and header.upper() in line.upper() and line.startswith('###'):
                        in_relevant_section = True
                        current_section = line + "\n"
                        break
                else:
                    # Only check for section end if we didn't find a new section start
                    if line.startswith('###') and in_relevant_section:
                        # End of current section, start of next
                        if current_section.strip():
                            sections.append(current_section.strip())
                        in_relevant_section = False
                        current_section = ""
                    elif in_relevant_section:
                        current_section += line + "\n"
            
            # Add the last section if it was relevant
            if current_section.strip() and in_relevant_section:
                sections.append(current_section.strip())
            
            return '\n\n---\n\n'.join(sections)
            
        except Exception as e:
            logger.error(f"Error extracting symptom sections: {str(e)}")
            return ""
    
    async def _call_gemini(self, prompt: str) -> str:
        """Call Gemini API"""
        try:
            url = f"{self.base_url}/{self.model}:generateContent"
            
            payload = {
                "contents": [
                    {
                        "parts": [
                            {"text": prompt}
                        ]
                    }
                ],
                "generationConfig": {
                    "temperature": 0.7,
                    "topP": 0.9,
                    "topK": 40,
                    "maxOutputTokens": 500,
                }
            }
            
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(
                    url,
                    json=payload,
                    params={"key": self.api_key}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data['candidates'][0]['content']['parts'][0]['text']
                else:
                    logger.warning(f"Gemini API error: {response.status_code}")
                    return ""
                    
        except Exception as e:
            logger.error(f"Error calling Gemini: {str(e)}")
            return ""
    
    def _parse_recommendations_response(self, response: str) -> Optional[List[str]]:
        """Parse recommendations from Gemini response"""
        try:
            if not response:
                return None
            
            lines = response.strip().split('\n')
            recommendations = []
            
            for line in lines:
                line = line.strip()
                if line and (line[0].isdigit() or line.startswith('-')):
                    # Remove numbering and bullets
                    rec = line.lstrip('0123456789.-) ').strip()
                    if rec and len(rec) > 5:  # Filter out empty/short lines
                        recommendations.append(rec)
            
            return recommendations if recommendations else None
            
        except Exception as e:
            logger.error(f"Error parsing recommendations: {str(e)}")
            return None
    
    def _parse_explanation_response(self, response: str) -> Optional[Dict[str, str]]:
        """Parse explanation from Gemini response"""
        try:
            if not response:
                return None
            
            lines = response.strip().split('\n')
            summary = lines[0] if lines else ""
            analysis = '\n'.join(lines[1:]) if len(lines) > 1 else ""
            
            return {
                "summary": summary,
                "analysis": analysis
            }
            
        except Exception as e:
            logger.error(f"Error parsing explanation: {str(e)}")
            return None
    
    def _parse_clinical_response(self, response: str) -> Optional[Dict[str, str]]:
        """Parse clinical response from Gemini using structured format"""
        try:
            if not response:
                return None
            
            lines = response.strip().split('\n')
            
            # Try to extract structured sections
            sections = {
                'risk_assessment': '',
                'differential_diagnosis': '',
                'red_flags': '',
                'immediate_actions': '',
                'medical_reasoning': ''
            }
            
            current_section = None
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                    
                # Check for section headers
                if line.startswith('1.') and 'Clinical Risk Assessment' in line:
                    current_section = 'risk_assessment'
                    continue
                elif line.startswith('2.') and 'Differential Diagnosis' in line:
                    current_section = 'differential_diagnosis'
                    continue
                elif line.startswith('3.') and 'Red Flag' in line:
                    current_section = 'red_flags'
                    continue
                elif line.startswith('4.') and 'Immediate Actions' in line:
                    current_section = 'immediate_actions'
                    continue
                elif line.startswith('5.') and 'Medical Reasoning' in line:
                    current_section = 'medical_reasoning'
                    continue
                elif line.startswith(('1.', '2.', '3.', '4.', '5.', '6.')) and current_section:
                    # Next section starts
                    current_section = None
                
                if current_section:
                    sections[current_section] += line + '\n'
            
            # Build clinical analysis from sections
            clinical_analysis = ""
            if sections['immediate_actions'].strip():
                clinical_analysis += "### Immediate Actions\n" + sections['immediate_actions'].strip() + "\n\n"
            if sections['red_flags'].strip():
                clinical_analysis += "### Red Flags\n" + sections['red_flags'].strip() + "\n\n"
            if sections['differential_diagnosis'].strip():
                clinical_analysis += "### Possible Conditions\n" + sections['differential_diagnosis'].strip() + "\n\n"
            if sections['medical_reasoning'].strip():
                clinical_analysis += "### Medical Reasoning\n" + sections['medical_reasoning'].strip() + "\n\n"
            
            # If no structured sections found, use symptom-specific guidance
            if not clinical_analysis.strip():
                # Look for symptom sections (marked with ---)
                symptom_sections = response.split('---')
                if len(symptom_sections) > 1:
                    clinical_analysis = '\n\n'.join([s.strip() for s in symptom_sections if s.strip()])
                else:
                    clinical_analysis = response.strip()
            
            # Create summary from risk assessment or first meaningful line
            summary = ""
            if sections['risk_assessment'].strip():
                # Extract risk level
                risk_lines = sections['risk_assessment'].split('\n')
                for line in risk_lines:
                    if 'EMERGENCY' in line.upper() or 'HIGH' in line.upper() or 'MODERATE' in line.upper() or 'LOW' in line.upper():
                        summary = line.strip()
                        break
            if not summary:
                summary_lines = [line for line in lines if line.strip() and not line.startswith(('#', '1.', '2.', '3.', '4.', '5.'))][:2]
                summary = ' '.join(summary_lines) if summary_lines else "Clinical assessment completed"
            
            return {
                "summary": summary,
                "clinical_analysis": clinical_analysis.strip()
            }
            
        except Exception as e:
            logger.error(f"Error parsing clinical response: {str(e)}")
            return {
                "summary": "Clinical assessment completed",
                "clinical_analysis": response.strip() if response else ""
            }
    
    def _get_risk_level(self, risk_score: float) -> str:
        """Get risk level from score"""
        if risk_score >= 0.8:
            return "CRITICAL"
        elif risk_score >= 0.7:
            return "HIGH"
        elif risk_score >= 0.5:
            return "MEDIUM"
        else:
            return "LOW"

# Global instance
gemini_service: Optional[GeminiService] = None

def get_gemini_service() -> GeminiService:
    """Get or create Gemini service instance"""
    global gemini_service
    if gemini_service is None:
        gemini_service = GeminiService()
    return gemini_service

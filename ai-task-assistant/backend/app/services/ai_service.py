import google.generativeai as genai
from typing import Dict, List, Optional
import json
import logging
from app.config import settings

# Configure logging
logger = logging.getLogger(__name__)

class AIService:
    def __init__(self):
        """Initialize Gemini client"""
        if not settings.gemini_api_key:
            logger.warning("Gemini API key not found. AI features will be disabled.")
            self.client = None
            self.model = None
            return
            
        try:
            genai.configure(api_key=settings.gemini_api_key)
            # Use Gemini 1.5 Flash (fast and free)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
            self.client = True
        except Exception as e:
            logger.error(f"Failed to initialize Gemini: {e}")
            self.client = None
            self.model = None
    
    def is_available(self) -> bool:
        """Check if AI service is available"""
        return self.client is not None and self.model is not None
    
    async def categorize_task(self, title: str, description: str = None) -> Dict[str, str]:
        """
        Auto-categorize a task using Gemini
        Returns: {"category": "Work", "reasoning": "..."}
        """
        if not self.is_available():
            return {"category": "General", "reasoning": "AI service not available"}
        
        # Prepare the prompt
        task_text = f"Title: {title}"
        if description:
            task_text += f"\nDescription: {description}"
        
        prompt = f"""
        Analyze this task and categorize it into one of these categories:
        - Work (professional tasks, meetings, reports, deadlines)
        - Personal (personal errands, self-care, family, hobbies)
        - Health (exercise, medical appointments, wellness, fitness)
        - Finance (bills, banking, investments, budgeting)
        - Shopping (groceries, purchases, errands, online orders)
        - Learning (courses, reading, skill development, research)
        - Home (cleaning, repairs, maintenance, gardening)
        - Social (events, friends, relationships, parties)
        - Travel (trips, planning, bookings, vacation)
        - General (anything that doesn't fit above)

        Task: {task_text}

        Respond with ONLY valid JSON format:
        {{"category": "CategoryName", "reasoning": "Brief explanation"}}
        """
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=150,
                )
            )
            
            result_text = response.text.strip()
            
            # Try to parse JSON response
            try:
                # Extract JSON from response
                if "{" in result_text and "}" in result_text:
                    json_start = result_text.find("{")
                    json_end = result_text.rfind("}") + 1
                    json_str = result_text[json_start:json_end]
                    result = json.loads(json_str)
                    return result
                else:
                    return {"category": "General", "reasoning": "Unable to parse AI response"}
                    
            except json.JSONDecodeError:
                return {"category": "General", "reasoning": "Invalid JSON from AI"}
                
        except Exception as e:
            logger.error(f"Error in categorize_task: {e}")
            return {"category": "General", "reasoning": f"AI error: {str(e)}"}
    
    async def suggest_priority(self, title: str, description: str = None) -> Dict[str, str]:
        """
        Suggest task priority using Gemini
        Returns: {"priority": "high", "reasoning": "..."}
        """
        if not self.is_available():
            return {"priority": "medium", "reasoning": "AI service not available"}
        
        task_text = f"Title: {title}"
        if description:
            task_text += f"\nDescription: {description}"
        
        prompt = f"""
        Analyze this task and suggest a priority level:
        - urgent (critical, time-sensitive, immediate action needed, deadlines today)
        - high (important, should be done soon, significant impact)
        - medium (normal importance, can be scheduled, routine tasks)
        - low (nice to have, can be done later, non-critical)

        Task: {task_text}

        Consider factors like:
        - Time sensitivity and deadlines
        - Impact on goals, work, or health
        - Dependencies on other people or tasks
        - Consequences of delay

        Respond with ONLY valid JSON format:
        {{"priority": "level", "reasoning": "Brief explanation"}}
        """
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=150,
                )
            )
            
            result_text = response.text.strip()
            
            if "{" in result_text and "}" in result_text:
                json_start = result_text.find("{")
                json_end = result_text.rfind("}") + 1
                json_str = result_text[json_start:json_end]
                result = json.loads(json_str)
                return result
            else:
                return {"priority": "medium", "reasoning": "Unable to parse AI response"}
                
        except Exception as e:
            logger.error(f"Error in suggest_priority: {e}")
            return {"priority": "medium", "reasoning": f"AI error: {str(e)}"}
    
    async def enhance_task(self, title: str, description: str = None) -> Dict[str, str]:
        """
        Enhance task with AI suggestions using Gemini
        Returns: {"enhanced_description": "...", "suggestions": "..."}
        """
        if not self.is_available():
            return {"enhanced_description": description or "", "suggestions": "AI service not available"}
        
        task_text = f"Title: {title}"
        if description:
            task_text += f"\nDescription: {description}"
        
        prompt = f"""
        Analyze this task and provide helpful enhancements:

        Task: {task_text}

        Please provide:
        1. A clearer, more detailed description (if the original is vague)
        2. Practical suggestions, tips, or steps to complete the task effectively
        3. Important things to consider or potential challenges

        Keep suggestions concise and actionable.

        Respond with ONLY valid JSON format:
        {{"enhanced_description": "clearer task description", "suggestions": "practical tips and steps"}}
        """
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.5,
                    max_output_tokens=300,
                )
            )
            
            result_text = response.text.strip()
            
            if "{" in result_text and "}" in result_text:
                json_start = result_text.find("{")
                json_end = result_text.rfind("}") + 1
                json_str = result_text[json_start:json_end]
                result = json.loads(json_str)
                return result
            else:
                return {"enhanced_description": description or "", "suggestions": "Unable to parse AI response"}
                
        except Exception as e:
            logger.error(f"Error in enhance_task: {e}")
            return {"enhanced_description": description or "", "suggestions": f"AI error: {str(e)}"}

# Create global AI service instance
ai_service = AIService()
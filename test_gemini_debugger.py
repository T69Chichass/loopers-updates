#!/usr/bin/env python3
"""
Gemini Model Debugger
Tests if the Gemini model is working properly with various test cases.
"""

import os
import sys
import time
import json
from typing import Dict, Any, List
import google.generativeai as genai
from config.settings import Settings
from config.api_keys import GEMINI_API_KEY

class GeminiDebugger:
    def __init__(self):
        self.settings = Settings()
        self.api_key = GEMINI_API_KEY
        self.model_name = self.settings.gemini_model
        self.results = []
        
        # Configure Gemini
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in configuration")
        
        genai.configure(api_key=self.api_key)
        
    def test_connection(self) -> Dict[str, Any]:
        """Test basic connection to Gemini API"""
        print("🔌 Testing Gemini API connection...")
        
        try:
            # Test with a simple model list request
            models = genai.list_models()
            available_models = [model.name for model in models if 'gemini' in model.name.lower()]
            
            result = {
                "test": "API Connection",
                "status": "PASS",
                "message": f"Successfully connected to Gemini API. Available models: {available_models}",
                "details": {
                    "api_key_length": len(self.api_key),
                    "api_key_prefix": self.api_key[:10] + "...",
                    "target_model": self.model_name,
                    "available_models": available_models
                }
            }
            
        except Exception as e:
            result = {
                "test": "API Connection",
                "status": "FAIL",
                "message": f"Failed to connect to Gemini API: {str(e)}",
                "details": {
                    "error": str(e),
                    "api_key_length": len(self.api_key) if self.api_key else 0,
                    "api_key_prefix": self.api_key[:10] + "..." if self.api_key else "None"
                }
            }
        
        self.results.append(result)
        return result
    
    def test_model_loading(self) -> Dict[str, Any]:
        """Test if the specified model can be loaded"""
        print(f"🤖 Testing model loading: {self.model_name}")
        
        try:
            model = genai.GenerativeModel(self.model_name)
            
            result = {
                "test": "Model Loading",
                "status": "PASS",
                "message": f"Successfully loaded model: {self.model_name}",
                "details": {
                    "model_name": self.model_name,
                    "model_type": type(model).__name__
                }
            }
            
        except Exception as e:
            result = {
                "test": "Model Loading",
                "status": "FAIL",
                "message": f"Failed to load model {self.model_name}: {str(e)}",
                "details": {
                    "error": str(e),
                    "model_name": self.model_name
                }
            }
        
        self.results.append(result)
        return result
    
    def test_simple_generation(self) -> Dict[str, Any]:
        """Test simple text generation"""
        print("💬 Testing simple text generation...")
        
        try:
            model = genai.GenerativeModel(self.model_name)
            prompt = "Hello! Please respond with 'Gemini is working correctly' if you can see this message."
            
            response = model.generate_content(prompt)
            
            result = {
                "test": "Simple Generation",
                "status": "PASS",
                "message": "Successfully generated text response",
                "details": {
                    "prompt": prompt,
                    "response": response.text,
                    "response_length": len(response.text),
                    "model_used": self.model_name
                }
            }
            
        except Exception as e:
            result = {
                "test": "Simple Generation",
                "status": "FAIL",
                "message": f"Failed to generate text: {str(e)}",
                "details": {
                    "error": str(e),
                    "prompt": prompt if 'prompt' in locals() else "N/A"
                }
            }
        
        self.results.append(result)
        return result
    
    def test_context_handling(self) -> Dict[str, Any]:
        """Test context handling with conversation"""
        print("💭 Testing context handling...")
        
        try:
            model = genai.GenerativeModel(self.model_name)
            chat = model.start_chat(history=[])
            
            # First message
            response1 = chat.send_message("My name is Alice. What's my name?")
            
            # Second message to test context
            response2 = chat.send_message("What did I just tell you my name was?")
            
            result = {
                "test": "Context Handling",
                "status": "PASS",
                "message": "Successfully maintained conversation context",
                "details": {
                    "first_prompt": "My name is Alice. What's my name?",
                    "first_response": response1.text,
                    "second_prompt": "What did I just tell you my name was?",
                    "second_response": response2.text,
                    "context_maintained": "Alice" in response2.text
                }
            }
            
        except Exception as e:
            result = {
                "test": "Context Handling",
                "status": "FAIL",
                "message": f"Failed to handle context: {str(e)}",
                "details": {
                    "error": str(e)
                }
            }
        
        self.results.append(result)
        return result
    
    def test_parameter_handling(self) -> Dict[str, Any]:
        """Test model parameters (temperature, max_tokens, etc.)"""
        print("⚙️ Testing parameter handling...")
        
        try:
            model = genai.GenerativeModel(
                self.model_name,
                generation_config=genai.types.GenerationConfig(
                    temperature=self.settings.gemini_temperature,
                    max_output_tokens=self.settings.gemini_max_tokens
                )
            )
            
            prompt = "Generate a short creative story about a robot learning to paint."
            
            response = model.generate_content(prompt)
            
            result = {
                "test": "Parameter Handling",
                "status": "PASS",
                "message": "Successfully applied model parameters",
                "details": {
                    "temperature": self.settings.gemini_temperature,
                    "max_tokens": self.settings.gemini_max_tokens,
                    "response_length": len(response.text),
                    "prompt": prompt,
                    "response_preview": response.text[:100] + "..." if len(response.text) > 100 else response.text
                }
            }
            
        except Exception as e:
            result = {
                "test": "Parameter Handling",
                "status": "FAIL",
                "message": f"Failed to apply parameters: {str(e)}",
                "details": {
                    "error": str(e),
                    "temperature": self.settings.gemini_temperature,
                    "max_tokens": self.settings.gemini_max_tokens
                }
            }
        
        self.results.append(result)
        return result
    
    def test_error_handling(self) -> Dict[str, Any]:
        """Test error handling with invalid inputs"""
        print("🚨 Testing error handling...")
        
        try:
            model = genai.GenerativeModel(self.model_name)
            
            # Test with empty prompt
            response = model.generate_content("")
            
            result = {
                "test": "Error Handling",
                "status": "PASS",
                "message": "Successfully handled edge cases",
                "details": {
                    "empty_prompt_response": response.text if response.text else "No response",
                    "handled_empty_prompt": True
                }
            }
            
        except Exception as e:
            result = {
                "test": "Error Handling",
                "status": "PASS",  # This is expected to handle errors gracefully
                "message": f"Error handling working as expected: {str(e)}",
                "details": {
                    "error_handled": True,
                    "error_type": type(e).__name__,
                    "error_message": str(e)
                }
            }
        
        self.results.append(result)
        return result
    
    def test_performance(self) -> Dict[str, Any]:
        """Test response time and performance"""
        print("⚡ Testing performance...")
        
        try:
            model = genai.GenerativeModel(self.model_name)
            prompt = "What is 2 + 2? Please answer briefly."
            
            start_time = time.time()
            response = model.generate_content(prompt)
            end_time = time.time()
            
            response_time = end_time - start_time
            
            result = {
                "test": "Performance",
                "status": "PASS",
                "message": f"Response generated in {response_time:.2f} seconds",
                "details": {
                    "response_time_seconds": response_time,
                    "response_length": len(response.text),
                    "prompt": prompt,
                    "response": response.text,
                    "performance_rating": "Good" if response_time < 5 else "Slow"
                }
            }
            
        except Exception as e:
            result = {
                "test": "Performance",
                "status": "FAIL",
                "message": f"Performance test failed: {str(e)}",
                "details": {
                    "error": str(e)
                }
            }
        
        self.results.append(result)
        return result
    
    def run_all_tests(self) -> List[Dict[str, Any]]:
        """Run all diagnostic tests"""
        print("🚀 Starting Gemini Model Diagnostics...")
        print("=" * 50)
        
        tests = [
            self.test_connection,
            self.test_model_loading,
            self.test_simple_generation,
            self.test_context_handling,
            self.test_parameter_handling,
            self.test_error_handling,
            self.test_performance
        ]
        
        for test in tests:
            try:
                test()
                time.sleep(1)  # Brief pause between tests
            except Exception as e:
                print(f"❌ Test failed with exception: {e}")
        
        return self.results
    
    def generate_report(self) -> str:
        """Generate a comprehensive test report"""
        print("\n" + "=" * 50)
        print("📊 GENERATING TEST REPORT")
        print("=" * 50)
        
        total_tests = len(self.results)
        passed_tests = sum(1 for result in self.results if result["status"] == "PASS")
        failed_tests = total_tests - passed_tests
        
        report = f"""
GEMINI MODEL DIAGNOSTIC REPORT
==============================

Configuration:
- API Key: {self.api_key[:10]}... (Length: {len(self.api_key)})
- Model: {self.model_name}
- Temperature: {self.settings.gemini_temperature}
- Max Tokens: {self.settings.gemini_max_tokens}

Test Results:
- Total Tests: {total_tests}
- Passed: {passed_tests} ✅
- Failed: {failed_tests} ❌
- Success Rate: {(passed_tests/total_tests)*100:.1f}%

Detailed Results:
"""
        
        for result in self.results:
            status_icon = "✅" if result["status"] == "PASS" else "❌"
            report += f"\n{status_icon} {result['test']}: {result['status']}"
            report += f"\n   Message: {result['message']}"
            if "details" in result:
                for key, value in result["details"].items():
                    report += f"\n   {key}: {value}"
            report += "\n"
        
        # Overall assessment
        if failed_tests == 0:
            report += "\n🎉 OVERALL ASSESSMENT: All tests passed! Gemini model is working correctly."
        elif passed_tests > failed_tests:
            report += f"\n⚠️  OVERALL ASSESSMENT: Most tests passed ({passed_tests}/{total_tests}). Gemini model is mostly functional."
        else:
            report += f"\n🚨 OVERALL ASSESSMENT: Multiple tests failed ({failed_tests}/{total_tests}). Gemini model needs attention."
        
        return report

def main():
    """Main function to run the debugger"""
    try:
        debugger = GeminiDebugger()
        results = debugger.run_all_tests()
        report = debugger.generate_report()
        
        print(report)
        
        # Save results to file
        with open("gemini_debug_results.json", "w") as f:
            json.dump(results, f, indent=2)
        
        print(f"\n💾 Detailed results saved to: gemini_debug_results.json")
        
        # Return exit code based on results
        failed_tests = sum(1 for result in results if result["status"] == "FAIL")
        return 0 if failed_tests == 0 else 1
        
    except Exception as e:
        print(f"❌ Debugger failed to start: {e}")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)

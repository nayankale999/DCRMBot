import json
import time
import re
from tools import DynamicsTools

# MOCK LLM RESPONSE (Replace this with actual LLM call in production)
# This corresponds to the "Example 1" in the system prompt.
MOCK_LLM_RESPONSE = """
{
  "user_intent": "create_opportunity",
  "clarifying_questions": [],
  "normalized_inputs": {
    "account_name": "Acme UK",
    "opportunity_topic": "migration project",
    "estimated_revenue": { "amount": 250000, "currency": "GBP" },
    "close_date": "2026-03-15",
    "contact_full_name": "John Patel"
  },
  "matching_candidates": {
    "accounts": [],
    "contacts": [],
    "opportunities": []
  },
  "action_plan": [
    { "step": 1, "action": "load_credentials", "inputs": { "path": "credentials.enc" } },
    { "step": 2, "action": "navigate_to", "inputs": { "url": "https://bowmen.crm11.dynamics.com/main.aspx?appid=59226ed2-a343-eb11-bb23-000d3a7fcea9&pagetype=entitylist&etn=opportunity&viewid=00000000-0000-0000-00aa-000010003000&viewType=1039" }, "depends_on_step": 1 },
    { "step": 3, "action": "login", "inputs": { "username": "nkale@bowmengroup.com", "password": "BGL2024Aug" }, "depends_on_step": 2 },
    { "step": 4, "action": "search_account", "inputs": { "name": "Acme UK" }, "depends_on_step": 3 },
    { "step": 5, "action": "create_opportunity", "inputs": { "account_id": "acc-123", "topic": "migration project", "estimated_revenue": {"amount": 250000, "currency": "GBP"}, "close_date": "2026-03-15", "primary_contact_id": "fake-contact-id" }, "depends_on_step": 4 }
  ],
  "final_confirmation_message": "Creating opportunity 'migration project' for Acme UK with £250,000 revenue closing 2026-03-15."
}
"""

def process_request(user_input, api_key=None):
    print(f"Processing input: {user_input}")
    
    # 1. Get Action Plan
    # If API Key is provided, use Real LLM (Implementation placeholder)
    # For now, default to Mock for demo purposes
    if api_key:
        print("Using Real LLM (Placeholder)...")
        # In a real app:
        # client = OpenAI(api_key=api_key)
        # response = client.chat.completions.create(...)
        # response_json = json.loads(response.choices[0].message.content)
        pass 

    # Default Mock Response
    # slightly adjusted to accept any input but run the hardcoded plan for demo
    print("[Thinking] Using Mock Response...")
    time.sleep(1)
    
    # SIMPLE MOCK LOGIC (For Demo Purposes)
    # real app would use LLM here
    
    normalized_input = user_input.lower()
    
    # Check for CREATE first to avoid issues with sentences like "Close date..."
    if "create" in normalized_input or "add" in normalized_input:
        # Default to the initial Create Plan
        response_json = json.loads(MOCK_LLM_RESPONSE)
        
        # Simple Parsing Logic to update the Mock Plan with User's Input
        
        # 1. Extract Revenue
        revenue_match = re.search(r'revenue\s*(?:of|is)?\s*(\d+(?:,\d+)?k?)', normalized_input)
        if revenue_match:
            try:
                raw_rev = revenue_match.group(1).replace(',', '').lower()
                multiplier = 1000 if 'k' in raw_rev else 1
                revenue = int(float(raw_rev.replace('k', ''))) * multiplier
                # Update Plan
                for step in response_json["action_plan"]:
                    if step["action"] == "create_opportunity":
                        step["inputs"]["estimated_revenue"]["amount"] = revenue
            except: pass

        # 2. Extract Account 
        # Heuristic: Try multiple patterns
        account_name = None
        
        # Pattern 1: "add [Name] opportunity"
        match1 = re.search(r'(?:add|create)\s+(.*?)\s+opportunity', normalized_input)
        if match1: account_name = match1.group(1).strip()
        
        # Pattern 2: "opportunity for [Name]"
        if not account_name:
            match2 = re.search(r'opportunity\s+for\s+(.*?)(?:\s+with|\s+and|\s+close|$)', normalized_input)
            if match2: account_name = match2.group(1).strip()
            
        # Pattern 3: "deal for [Name]"
        if not account_name:
            match3 = re.search(r'deal\s+for\s+(.*?)(?:\s+with|\s+and|\s+close|$)', normalized_input)
            if match3: account_name = match3.group(1).strip()
            
        if account_name and len(account_name) > 2:
            print(f"Extracted Account Name: {account_name}")
            for step in response_json["action_plan"]:
                if step["action"] == "search_account":
                    step["inputs"]["name"] = account_name
                if step["action"] == "create_opportunity":
                    step["inputs"]["account_id"] = f"mock-acc-id-{account_name}"


        # 3. Extract Topic (heuristic: "opportunity for [Topic] with/and")
        # Try specific pattern first
        topic_match = re.search(r'opportunity\s+(?:for|named)\s+(.*?)\s+(?:with|and|close)', normalized_input)
        if topic_match:
            topic = topic_match.group(1).strip()
            for step in response_json["action_plan"]:
                if step["action"] == "create_opportunity":
                    step["inputs"]["topic"] = topic
        else:
             # Fallback: If no topic found, use a chunk of the input or the whole usage intent
             # This prevents "migration project" default if the pattern doesn't match
             # We try to strip "add ... opportunity" prefix
             cleaned = re.sub(r'^(?:add|create)\s+.*?\s+opportunity\s+', '', normalized_input).strip()
             if cleaned and len(cleaned) > 3:
                 for step in response_json["action_plan"]:
                    if step["action"] == "create_opportunity":
                        step["inputs"]["topic"] = cleaned.title()

        # 4. Extract Close Date (heuristic: "close date [Date]")
        date_match = re.search(r'close date\s+(?:of|is)?\s+(.*?)(?:$|and|with)', normalized_input)
        if date_match:
            close_date = date_match.group(1).strip()
            for step in response_json["action_plan"]:
                if step["action"] == "create_opportunity":
                    step["inputs"]["close_date"] = close_date

        # Ensure we use user credentials
        for step in response_json["action_plan"]:
            if step["action"] == "login":
                 step["inputs"]["username"] = "nkale@bowmengroup.com"
                 step["inputs"]["password"] = "BGL2024Aug"
        
        response_json["final_confirmation_message"] = f"Creating Opportunity based on: '{user_input}'"

    elif "close" in normalized_input:
         # Mock Plan for Closing an Opportunity
         print(f"DEBUG: Processing Close Intent. Input: '{normalized_input}'")
         
         status = "Won"
         if "lost" in normalized_input:
             status = "Lost"
         
         print(f"DEBUG: Detected Status: {status}")

         response_json = {
          "user_intent": "update_opportunity",
          "action_plan": [
            { "step": 1, "action": "load_credentials", "inputs": { "path": "credentials.enc" } },
            { "step": 2, "action": "navigate_to", "inputs": { "url": "https://bowmen.crm11.dynamics.com/main.aspx?appid=59226ed2-a343-eb11-bb23-000d3a7fcea9&pagetype=entitylist&etn=opportunity&viewid=00000000-0000-0000-00aa-000010003000&viewType=1039" }, "depends_on_step": 1 },
            { "step": 3, "action": "login", "inputs": { "username": "nkale@bowmengroup.com", "password": "BGL2024Aug" }, "depends_on_step": 2 },
            { "step": 4, "action": "search_opportunity", "inputs": { "topic": "migration project" }, "depends_on_step": 3 },
            { "step": 5, "action": "close_opportunity", "inputs": { "opportunity_id": "opp-123", "status": status }, "depends_on_step": 4 }
          ],
          "final_confirmation_message": f"Closing opportunity 'migration project' as {status}."
        }
         
         # 3. Extract Topic and Account for Close
         # Parsing: "Close [Topic] as [Status] for [Account]"
         # Regex groups: 1=Topic, 2=Account (optional)
         
         # Regex explanation:
         # close ... : match close and optional 'opportunity/deal'
         # (.*?) : Group 1 - TOPIC (non-greedy until next part)
         # (?: ... )? : Optional Status part (ignored for topic extraction)
         # (?:for\s+(.*?))? : Optional Group 2 - ACCOUNT (starts with 'for')
         # $ : End of string
         
         # We need a more flexible approach:
         # 1. Extract extraction of Status (Done above)
         # 2. Remove Status text from input to simplify Topic/Account extraction
         
         clean_input = normalized_input.replace(f"as {status.lower()}", "").replace("as won", "").replace("as lost", "")
         
         # Now input is like "close [Topic] for [Account]"
         match = re.search(r'close\s+(?:opportunity\s+|deal\s+)?(.*?)(?:\s+for\s+(.*)|$)', clean_input)
         
         if match:
             raw_topic = match.group(1).strip()
             topic = re.sub(r'\s+(?:deal|opportunity)$', '', raw_topic).strip()
             
             account_name_extracted = None
             if match.group(2):
                 account_name_extracted = match.group(2).strip()
             
             print(f"DEBUG: Extracted Topic: '{topic}', Account: '{account_name_extracted}'")
             
             if topic and topic.lower() not in ["opportunity", "deal", "the"]:
                 for step in response_json["action_plan"]:
                     if step["action"] == "search_opportunity":
                         step["inputs"]["topic"] = topic
                         if account_name_extracted:
                             step["inputs"]["account_name"] = account_name_extracted
                             
                 response_json["final_confirmation_message"] = f"Closing opportunity '{topic}'"
                 if account_name_extracted:
                     response_json["final_confirmation_message"] += f" for {account_name_extracted}"
                 response_json["final_confirmation_message"] += f" as {status}."
    else:
        # Fallback for unclear intent in Mock Mode
        response_json = {
            "user_intent": "clarify",
            "final_confirmation_message": "I didn't understand if you want to Create or Close. Try saying 'Create a deal' or 'Close a deal'.",
            "action_plan": []
        }

    
    action_plan = response_json.get("action_plan", [])
    logs = []
    
    # 2. Execute Action Plan
    tools = DynamicsTools(headless=False) 
    
    try:
        print("\n[Execution] Starting automation...")
        logs.append("[Execution] Starting automation...")
        for step in action_plan:
            log_msg = f"Step {step['step']}: {step['action']}"
            print(log_msg)
            logs.append(log_msg)
            
            result = tools.execute_action(step)
            
            # Log result if it's simple
            if isinstance(result, dict) and "error" in result:
                err_msg = f"Step {step['step']} Failed: {result['error']}"
                print(err_msg)
                logs.append(err_msg)
                logs.append("[Failure] Automation stopped due to error.")
                return response_json, logs
            else:
                print(f"Result: {result}")
                
            time.sleep(1) 
            
        logs.append("[Success] All steps completed.")
        return response_json, logs
        
    except Exception as e:
        err_msg = f"[Error] Automation failed: {e}"
        print(err_msg)
        logs.append(err_msg)
        return response_json, logs
    finally:
        time.sleep(2)
        tools.stop_browser()

if __name__ == "__main__":
    print("--- Dynamics 365 Deal Intake Agent ---")
    user_input = "Create a deal for Acme UK, migration project, 250k closing 15 March 2026, contact John Patel"
    process_request(user_input)

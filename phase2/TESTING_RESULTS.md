

# Phase 2: Rule-Based Chatbot Testing Results

## 1. Testing Environment

- Chatbot: AI Career Guidance and Placement Chatbot – Phase 2
- Testing Method: Web Browser Testing
- Backend: Python, FastAPI
- Inference Engine: Forward Chaining and Backward Chaining
- Knowledge Base: Rule-Based Knowledge Base
- Execution: Localhost
- Internet Requirement: Not required during chatbot operation

## 2. Test Cases and Results

| TC | Test Input | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| TC01 | Hello | Chatbot responds with a greeting | Bot asks user to explain the question in more detail | Fail |
| TC02 | I want placement guidance | Bot asks user to select a preparation area | Bot displays Java, DSA, SQL, Aptitude, Interview and Resume options | Pass |
| TC03 | Java → I know OOP and Collections | Bot identifies Java readiness | Bot confirms Java readiness based on defined rules | Pass |
| TC04 | Why am I Java ready? | Bot explains the reasoning | Bot explains that OOP and Collections satisfy Java readiness requirements | Pass |
| TC05 | DSA → I know arrays, strings and linked lists | Bot identifies DSA readiness | Bot confirms DSA readiness based on defined rules | Pass |
| TC06 | SQL → I know SELECT queries and JOINs | Bot identifies SQL readiness | Bot confirms SQL readiness based on defined rules | Pass |
| TC07 | I want interview preparation | Bot provides interview guidance | Bot asks the user to provide learned topics | Partial |
| TC08 | I want resume guidance | Bot provides resume guidance | Bot asks the user to provide learned topics | Partial |
| TC09 | How is my readiness calculated? | Bot explains readiness assessment rules | Bot asks the user to explain the question in more detail | Fail |
| TC10 | What is the weather? | Bot handles an unrelated query appropriately | Bot asks the user to explain the question in more detail | Pass |

## 3. Summary of Results

- Total Test Cases: 10
- Passed: 6
- Partially Passed: 2
- Failed: 2

## 4. Observations

The chatbot successfully recognizes placement guidance requests and evaluates Java, DSA and SQL readiness using predefined knowledge-based rules. It also provides explanations for readiness conclusions.

However, greeting recognition, general readiness explanations, and detailed interview and resume guidance require further improvement.

## 5. Conclusion

Testing demonstrates that the Phase 2 rule-based chatbot can perform basic career readiness assessment and rule-based reasoning through a local web interface without depending on an external AI API. The results also identify areas for future enhancement, including greeting recognition and more detailed career guidance.


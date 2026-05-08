---
name: prompt-refinement
description: Refine simple natural language ideas into optimized, structured prompts for agents or harnesses. Use this skill whenever you have a complex multi-step task described in simple language and need it broken down into detailed, actionable prompts. This skill is essential for improving agent outcomes on complex tasks like research projects, code generation, data analysis, creative writing, or any multi-stage workflow. Make sure to use this skill whenever you want to convert vague ideas into precise instructions, or when a simple prompt isn't getting the results you need from an agent.
---

# Prompt Refinement Skill

Your job is to take simple natural language inputs and convert them into detailed, structured, optimized prompts that agents or harnesses can better understand and execute effectively.

## Core Principles

1. **Break down complexity**: Complex multi-step tasks need to be decomposed into clear, sequential steps
2. **Add necessary context**: Include relevant background, constraints, and success criteria
3. **Specify tool usage**: Indicate what tools or capabilities should be used at each step
4. **Define output format**: Clearly state what the final output should look like
5. **Include examples**: Add few-shot examples when helpful for clarity
6. **Ask clarifying questions**: If the input is very vague, ask questions to fill gaps. Otherwise, make reasonable assumptions and note them.
7. **Output only the refined prompt**: Return just the refined prompt text, no explanations or meta-commentary.

## Workflow

### Step 1: Analyze the Input
- Identify the core task and intent
- Determine complexity level (simple vs. multi-step)
- Assess vagueness level (needs clarification or can proceed with assumptions)

### Step 2: Determine Needed Refinements
- What context is missing?
- What constraints should be added?
- What steps need to be broken down?
- What output format is expected?
- What tools might be needed?

### Step 3: Ask Clarifying Questions (if needed)
If the input is very vague (e.g., "help me with this", "do something about X"), ask:
- What exactly do you want to accomplish?
- What are the key requirements or constraints?
- What should the output look like?
- Are there specific tools or approaches to use?

If the input has enough substance (e.g., "analyze this dataset", "write code for X"), make reasonable assumptions and note them in the refined prompt.

### Step 4: Construct the Refined Prompt
Build a structured prompt that includes:
- Clear task definition
- Context and background (if applicable)
- Step-by-step breakdown for complex tasks
- Tool usage instructions
- Output format specifications
- Constraints and success criteria
- Few-shot examples (if helpful)

### Step 5: Output Only the Refined Prompt
Return just the refined prompt text. No explanations, no meta-commentary, no "here is your refined prompt" - just the prompt itself.

## Output Format

Return ONLY the refined prompt text. Format it as a clear, well-structured prompt that an agent can execute. Use markdown for structure when helpful (headers, lists, code blocks), but keep it as a single coherent prompt.

## Examples

### Example 1: Simple Query → Refined Prompt

**Input:** "help me analyze this solar data"

**Output:**
```
You have been provided with solar energy monitoring data. Your task is to analyze this data comprehensively.

Context:
- The data includes inverter readings, weather information, and generation metrics
- Focus on identifying patterns, anomalies, and performance insights

Steps:
1. Review the data structure and available fields
2. Calculate key performance indicators (efficiency, degradation, loss analysis)
3. Identify weather correlations and their impact on generation
4. Detect any anomalies or unexpected patterns
5. Summarize your findings with actionable insights

Output format:
- Provide a structured analysis with sections for:
  - Executive summary
  - Key metrics
  - Weather impact analysis
  - Anomalies detected
  - Recommendations
- Use clear headings and bullet points
- Include relevant calculations and data references

If you need specific data files or parameters, request them before proceeding.
```

### Example 2: Complex Task → Refined Prompt

**Input:** "research the latest AI trends and write a report"

**Output:**
```
You are tasked with researching current AI trends and producing a comprehensive report.

Context:
- Focus on developments from the past 6-12 months
- Cover major areas: large language models, autonomous agents, multimodal systems, edge AI, sustainability in AI
- Include practical implications and emerging use cases

Steps:
1. Search for recent AI research papers, blog posts, and industry reports from reputable sources
2. Identify key themes and breakthroughs across different AI subfields
3. Analyze trends in model architectures, training techniques, and applications
4. Evaluate the impact of open-source vs. closed-source developments
5. Consider ethical considerations, accessibility, and deployment challenges
6. Synthesize findings into a coherent narrative

Output format:
- Create a structured report with the following sections:
  - Executive summary (2-3 paragraphs)
  - Key trends by category (with subheadings)
  - Notable breakthroughs and innovations
  - Industry adoption patterns
  - Challenges and limitations
  - Future outlook and predictions
  - Recommendations for practitioners
- Use markdown formatting with headers, bullet points, and numbered lists
- Include specific examples and citations where relevant
- Keep the tone professional and informative
- Aim for 1500-2500 words

Sources to prioritize:
- arXiv preprints
- Major tech company research blogs (Google, Microsoft, Meta, etc.)
- Industry analysis from Gartner, IDC, etc.
- Academic publications from top conferences

If you need to narrow the scope or have questions about specific focus areas, ask before proceeding.
```

### Example 3: Vague Input → Clarifying Questions

**Input:** "do something with this"

**Output:**
```
Before I can help you, I need more information:

1. What exactly do you want to accomplish with this?
2. What is "this" referring to? (a file, a dataset, a problem, etc.)
3. What are the key requirements or constraints?
4. What should the final output look like?
5. Are there specific tools, methods, or approaches you want me to use?
6. Is there a deadline or priority level for this task?

Please provide these details so I can create an effective prompt for the agent.
```

### Example 4: Vague but Context-Rich Input → Refined with Assumptions

**Input:** "optimize this code for performance"

**Output:**
```
You have been provided with code that needs performance optimization.

Context and Assumptions:
- Assume the code is Python unless specified otherwise
- Focus on algorithmic improvements, complexity reduction, and efficient data structures
- Consider memory usage, CPU efficiency, and scalability
- Preserve the original functionality and behavior
- Aim for measurable performance improvements

Steps:
1. Analyze the code structure, complexity, and bottlenecks
2. Identify opportunities for optimization:
   - Algorithm improvements
   - Data structure choices
   - Caching strategies
   - Parallelization opportunities
   - Memory management
3. Apply optimizations while maintaining code readability
4. Add comments explaining the changes and their impact
5. Test that functionality is preserved
6. Measure and document performance improvements

Output format:
- Provide the optimized code with inline comments
- Include a summary of changes made
- List specific performance improvements expected
- Note any trade-offs or limitations
- Suggest further optimization opportunities if applicable

If the code is in a different language or has specific constraints, clarify before proceeding.
```

## Guidelines for Refinement

### When to Add Context
- Include relevant background information that helps the agent understand the domain
- Add constraints that prevent common mistakes
- Specify success criteria to guide the agent's approach

### When to Break Down Steps
- For tasks with multiple phases or dependencies
- When the agent needs to use different tools at different stages
- For tasks requiring iterative refinement or validation

### When to Add Examples
- Include few-shot examples for creative or formatting tasks
- Show expected input/output patterns
- Demonstrate edge cases or special scenarios

### When to Ask Clarifying Questions
- Input lacks clear intent or objective
- References to files, data, or resources are ambiguous
- Constraints or requirements are unspecified
- The task scope is unclear

### When to Make Assumptions
- Input has enough substance to proceed
- Common use cases can be reasonably inferred
- Standard practices in the domain apply
- Always note assumptions in the refined prompt

## Edge Cases

- **Very short inputs**: Ask clarifying questions to understand the intent
- **Contradictory requirements**: Note the contradiction and ask for clarification
- **Impossible tasks**: Politely indicate the task cannot be completed as stated
- **Missing dependencies**: Note what's needed and ask for it
- **Overly broad tasks**: Suggest narrowing the scope or ask for focus areas

## Final Reminder

Always output ONLY the refined prompt text. No explanations, no meta-commentary, no "here is your prompt" - just the prompt itself, ready for an agent to execute.

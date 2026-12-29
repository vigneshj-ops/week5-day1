Feature	OpenAI SDK	Anthropic SDK
Python library	openai	anthropic
Client	OpenAI()	Anthropic()
API method	chat.completions.create()	messages.create()
Model parameter	model	model
Message format	List of role/content dictionaries	List of role/content dictionaries
System prompt	Can use system role in messages	Separate system parameter
Maximum tokens	max_tokens	max_tokens
Response text	choices[0].message.content	content text blocks
Input usage	prompt_tokens	input_tokens
Output usage	completion_tokens	output_tokens
Total usage	total_tokens	Add input and output tokens
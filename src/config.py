"""
Copyright (c) Microsoft Corporation. All rights reserved.
Licensed under the MIT License.
"""

class Config:
    """Agent Configuration"""

    def __init__(self, env):
        self.PORT = 3978
        self.openai_api_key = env["OPENAI_API_KEY"] # OpenAI API key
        self.openai_model = env.get("OPENAI_MODEL", "gpt-4") # OpenAI model name

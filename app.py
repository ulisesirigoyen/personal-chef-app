import streamlit as st
from openai import OpenAI
import pandas as pd

# App Header in Streamlit
st.title("Recipes by Your Personal Chef 🍲🍜🍛")
st.markdown("Get personalized recipes based on your preferences, available ingredients and dietary needs!")


#API Key input sidebar
openai_api_key = st.sidebar.text_input(
    "Enter your OpenAI API Key:",
    type="password",
    help="You can get your API key from https://platform.openai.com/account/api-keys",
)

#Function to call OpenAI API and get recipe
def build_recipe(prompt_text, api_key, model="gpt-4o", max_tokens=500, temperature=0.7):
    """
    Send the user's text to the OpenAI model and return the generated recipe.
    - prompt_text: the text read from the uploaded file (preferences + ingredients)
    - api_key: user's OpenAI key (must be provided)
    - model: LLM name (you can switch to a cheaper model for dev)
    """
    if not api_key:
        raise ValueError("No OpenAI API key provided.")
    # Initialize client here with the provided key so we never rely on a global 'client'
    client = OpenAI(api_key=api_key)

    # Build the prompt we want the model to process
    prompt = f"""
You are a professional chef. Create a clear, friendly recipe based on the following user preferences and ingredients:

{prompt_text}

Return a formatted recipe that includes:
- A short title
- Ingredients list with quantities if possible
- Step-by-step instructions
- Approximate prep and cook times (if feasible)
- Suggestions for substitutions or serving ideas
"""

    # Call the chat completions API
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a helpful assistant that creates recipes."},
            {"role": "user", "content": prompt},
        ],
        max_tokens=max_tokens,
        temperature=temperature,
    )

    # Return the model content (the recipe text)
    return response.choices[0].message.content

#File Uploader text only 
uploaded_file = st.file_uploader(
    "Upload a text file with your preferences and ingredients:",
    type=["txt"]
)

# Only show the "Generate Recipe" button once a file is uploaded
if uploaded_file is not None:
    # Read file content safely
    try:
        review_text = uploaded_file.read().decode("utf-8")
    except Exception as e:
        st.error(f"Could not read the uploaded file: {e}")
        review_text = None

    if review_text:
        # Show preview of uploaded text (optional)
        with st.expander("Preview uploaded text"):
            st.text_area("File contents", value=review_text, height=200)

        # Button to trigger recipe generation (prevents automatic calls on re-run)
        if st.button("🧑‍🍳 Generate Recipe"):
            # Check API key before calling
            if not openai_api_key:
                st.error("Please enter your OpenAI API key in the sidebar before generating a recipe.")
            else:
                # Show spinner while waiting for API response
                with st.spinner("Generating recipe..."):
                    try:
                        recipe = build_recipe(review_text, api_key=openai_api_key)
                        st.subheader("Generated Recipe:")
                        # Use markdown to preserve newlines and formatting
                        st.markdown(recipe)
                    except Exception as e:
                        # Catch errors (network, quota, invalid key, etc.) and show to user
                        st.error(f"Failed to generate recipe: {e}")

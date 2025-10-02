import re
import sys
import os
from openai import OpenAI

# Create the client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Extract frames
def extract_frames(tex_file):
    with open(tex_file, "r", encoding="utf-8") as f:
        content = f.read()
    frames = re.findall(r"\\begin{frame}.*?\\end{frame}", content, re.DOTALL)
    return frames

# Translate text via OpenAI API
def translate_text(prompt_text):
    system_message = "You are a French translator who preserves LaTeX, math, and formatting exactly as is."
    user_message = f"Translate the following Beamer slide text into French:\n\n{prompt_text}"

    response = client.chat.completions.create(
        model="gpt-4-turbo",  # or "gpt-4-0613" if you prefer
        messages=[
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_message}
        ],
        temperature=0
    )
    return response.choices[0].message.content

# Split list into batches
def chunk_list(lst, n):
    for i in range(0, len(lst), n):
        yield lst[i:i+n]

# Main workflow
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 gpt_translate.py <path_to_tex_file> [batch_size]")
        sys.exit(1)

    input_file = os.path.expanduser(sys.argv[1])
    batch_size = int(sys.argv[2]) if len(sys.argv) > 2 else 5

    if not os.path.isfile(input_file):
        print(f"File not found: {input_file}")
        sys.exit(1)

    output_file = os.path.splitext(input_file)[0] + "_fr.tex"

    # Read full content
    with open(input_file, "r", encoding="utf-8") as f:
        full_content = f.read()

    frames = extract_frames(input_file)

    # Write original content up to first frame
    with open(output_file, "w", encoding="utf-8") as f_out:
        first_frame_match = re.search(r"\\begin{frame}", full_content)
        if first_frame_match:
            f_out.write(full_content[:first_frame_match.start()])

    # Process frames in batches
    for batch_index, batch in enumerate(chunk_list(frames, batch_size), 1):
        print(f"\nTranslating batch {batch_index}/{(len(frames)+batch_size-1)//batch_size} ({len(batch)} slides)...")
        prompt_text = "\n\n".join(batch)
        translated_batch = translate_text(prompt_text)

        # Split batch back into individual frames
        split_batch = re.findall(r"\\begin{frame}.*?\\end{frame}", translated_batch, re.DOTALL)
        if len(split_batch) != len(batch):
            print(f"Warning: batch {batch_index} returned {len(split_batch)} frames, expected {len(batch)}")

        # Append each translated frame to file and print
        with open(output_file, "a", encoding="utf-8") as f_out:
            for i, frame in enumerate(split_batch):
                print(f"\n--- Translated Frame {((batch_index-1)*batch_size)+i+1} ---")
                print(frame)
                f_out.write(frame + "\n\n")  # extra newline for spacing

    # Append any remaining content after the last frame
    last_frame_match = re.search(r"\\end{frame}(?!.*\\begin{frame})", full_content, re.DOTALL)
    if last_frame_match:
        with open(output_file, "a", encoding="utf-8") as f_out:
            f_out.write(full_content[last_frame_match.end():])

    print(f"\nTranslated .tex file saved as {output_file}")

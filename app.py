import gradio as gr
import torch
import torch.nn.functional as F
from transformers import AutoTokenizer, AutoModelForSequenceClassification

# Load model and tokenizer from saved weights
MODEL_PATH = "./takemeter_model"

tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)
model.eval()

id2label = {
    0: "analysis",
    1: "hot_take",
    2: "reaction"
}

label_descriptions = {
    "analysis": "A structured argument using specific, verifiable evidence — tactics, stats, or historical comparisons.",
    "hot_take": "A bold, confident opinion stated without meaningful supporting evidence.",
    "reaction": "An immediate emotional response to a specific match, result, or moment."
}

def classify(post):
    if not post.strip():
        return "Please enter a post.", "", ""

    inputs = tokenizer(post, return_tensors="pt", truncation=True, padding=True, max_length=128)

    with torch.no_grad():
        outputs = model(**inputs)

    probs = F.softmax(outputs.logits, dim=-1)[0]
    pred_id = torch.argmax(probs).item()
    pred_label = id2label[pred_id]
    confidence = probs[pred_id].item()

    label_output = f"**{pred_label}** ({confidence:.1%} confidence)"
    description = label_descriptions[pred_label]

    all_scores = "\n".join(
        f"{id2label[i]}: {probs[i].item():.1%}"
        for i in range(len(id2label))
    )

    return label_output, description, all_scores


with gr.Blocks(title="TakeMeter") as demo:
    gr.Markdown("# TakeMeter — r/soccer Discourse Classifier")
    gr.Markdown("Paste an r/soccer post to classify it as `analysis`, `hot_take`, or `reaction`.")

    with gr.Row():
        with gr.Column():
            post_input = gr.Textbox(
                label="Post",
                placeholder="e.g. The fullback kept getting isolated because the winger refused to track back.",
                lines=4
            )
            classify_btn = gr.Button("Classify", variant="primary")

        with gr.Column():
            label_output = gr.Markdown(label="Prediction")
            description_output = gr.Textbox(label="What this label means", interactive=False)
            scores_output = gr.Textbox(label="All label scores", interactive=False)

    classify_btn.click(
        fn=classify,
        inputs=post_input,
        outputs=[label_output, description_output, scores_output]
    )

    gr.Examples(
        examples=[
            ["The fullback kept getting isolated because the winger refused to track back."],
            ["This manager is completely clueless."],
            ["What a finish. That was unreal."],
        ],
        inputs=post_input
    )

demo.launch()

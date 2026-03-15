from ultralytics import YOLO

# load pretrained model
model = YOLO("yolov8n.pt")

# run detection on sample image
results = model("https://ultralytics.com/images/bus.jpg")

print("YOLO is working!")
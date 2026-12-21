# ==========================================================
# CIFAR-10 IMAGE CLASSIFICATION USING PYTORCH
# CNN DEEP LEARNING PROJECT - CPU VERSION
# ==========================================================

import os
import time
import copy
import torch
import torch.nn as nn
import torch.optim as optim
import torchvision
import torchvision.transforms as transforms
import matplotlib.pyplot as plt
import numpy as np

from torch.utils.data import DataLoader, random_split
from torchvision.datasets import CIFAR10
from PIL import Image
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay


# ==========================================================
# 1. CONFIGURATION
# ==========================================================

torch.manual_seed(42)
np.random.seed(42)

# CPU configuration
device = torch.device("cpu")

torch.set_num_threads(4)

BATCH_SIZE = 128

TARGET_MINUTES = 12

TARGET_SECONDS = TARGET_MINUTES * 60

NUM_CLASSES = 10

os.makedirs("data", exist_ok=True)
os.makedirs("saved_model", exist_ok=True)
os.makedirs("outputs", exist_ok=True)

classes = [
    "airplane",
    "automobile",
    "bird",
    "cat",
    "deer",
    "dog",
    "frog",
    "horse",
    "ship",
    "truck"
]

print("=" * 60)
print("       CIFAR-10 PYTORCH IMAGE CLASSIFICATION")
print("=" * 60)

print("Device:", device)
print("CPU threads:", torch.get_num_threads())
print("Training target:", TARGET_MINUTES, "minutes")


# ==========================================================
# 2. DATA PREPROCESSING
# ==========================================================

transform = transforms.Compose([

    transforms.ToTensor(),

    transforms.Normalize(
        (0.4914, 0.4822, 0.4465),
        (0.2470, 0.2435, 0.2616)
    )

])


# ==========================================================
# 3. DOWNLOAD CIFAR-10 DATASET
# ==========================================================

print("\nDownloading/loading CIFAR-10...")

full_dataset = CIFAR10(
    root="./data",
    train=True,
    download=True,
    transform=transform
)

test_dataset = CIFAR10(
    root="./data",
    train=False,
    download=True,
    transform=transform
)

print("\nDataset loaded!")

print("Total training images:", len(full_dataset))
print("Total testing images:", len(test_dataset))


# ==========================================================
# 4. TRAINING AND VALIDATION SPLIT
# ==========================================================

train_size = 45000

val_size = 5000

train_dataset, val_dataset = random_split(

    full_dataset,

    [train_size, val_size],

    generator=torch.Generator().manual_seed(42)

)

train_loader = DataLoader(

    train_dataset,

    batch_size=BATCH_SIZE,

    shuffle=True,

    num_workers=0

)

val_loader = DataLoader(

    val_dataset,

    batch_size=BATCH_SIZE,

    shuffle=False,

    num_workers=0

)

test_loader = DataLoader(

    test_dataset,

    batch_size=BATCH_SIZE,

    shuffle=False,

    num_workers=0

)

print("\nTraining images:", train_size)
print("Validation images:", val_size)
print("Testing images:", len(test_dataset))


# ==========================================================
# 5. BUILD CNN MODEL
# ==========================================================

class CNNModel(nn.Module):

    def __init__(self):

        super(CNNModel, self).__init__()

        self.features = nn.Sequential(

            # Convolution block 1

            nn.Conv2d(3, 32, kernel_size=3, padding=1),

            nn.BatchNorm2d(32),

            nn.ReLU(),

            nn.MaxPool2d(2, 2),


            # Convolution block 2

            nn.Conv2d(32, 64, kernel_size=3, padding=1),

            nn.BatchNorm2d(64),

            nn.ReLU(),

            nn.MaxPool2d(2, 2),


            # Convolution block 3

            nn.Conv2d(64, 128, kernel_size=3, padding=1),

            nn.BatchNorm2d(128),

            nn.ReLU(),

            nn.MaxPool2d(2, 2)

        )

        self.classifier = nn.Sequential(

            nn.Flatten(),

            nn.Linear(128 * 4 * 4, 256),

            nn.ReLU(),

            nn.Dropout(0.3),

            nn.Linear(256, NUM_CLASSES)

        )


    def forward(self, x):

        x = self.features(x)

        x = self.classifier(x)

        return x


# Create model

model = CNNModel().to(device)

print("\n========== CNN ARCHITECTURE ==========")

print(model)

total_parameters = sum(
    p.numel() for p in model.parameters()
)

print("Total parameters:", total_parameters)


# ==========================================================
# 6. LOSS FUNCTION AND OPTIMIZER
# ==========================================================

criterion = nn.CrossEntropyLoss()

optimizer = optim.Adam(

    model.parameters(),

    lr=0.001

)


# ==========================================================
# 7. TRAINING FUNCTION
# ==========================================================

train_losses = []

train_accuracies = []

epoch_count = 0

total_training_start = time.perf_counter()

print("\n========== TRAINING STARTED ==========")

print("Training will stop after approximately 12 minutes.")

stop_training = False

while not stop_training:

    model.train()

    running_loss = 0.0

    correct = 0

    total = 0

    batches = 0

    epoch_start = time.perf_counter()

    for images, labels in train_loader:

        images = images.to(device)

        labels = labels.to(device)

        # Forward propagation

        outputs = model(images)

        loss = criterion(outputs, labels)

        # Backpropagation

        optimizer.zero_grad()

        loss.backward()

        optimizer.step()

        # Calculate statistics

        running_loss += loss.item()

        _, predicted = torch.max(outputs, 1)

        total += labels.size(0)

        correct += (predicted == labels).sum().item()

        batches += 1

        elapsed = time.perf_counter() - total_training_start

        # Stop at the time budget, after a complete batch

        if elapsed >= TARGET_SECONDS:

            stop_training = True

            break


    if batches > 0:

        epoch_count += 1

        epoch_loss = running_loss / batches

        epoch_accuracy = 100 * correct / total

        train_losses.append(epoch_loss)

        train_accuracies.append(epoch_accuracy)

        epoch_time = time.perf_counter() - epoch_start

        print(

            f"Epoch {epoch_count} | "

            f"Loss: {epoch_loss:.4f} | "

            f"Accuracy: {epoch_accuracy:.2f}% | "

            f"Time: {epoch_time:.1f}s"

        )

    elapsed = time.perf_counter() - total_training_start

    if elapsed >= TARGET_SECONDS:

        stop_training = True


training_time = time.perf_counter() - total_training_start

print("\n========== TRAINING COMPLETED ==========")

print("Epochs completed:", epoch_count)

print("Training time:", round(training_time / 60, 2), "minutes")


# ==========================================================
# 8. VALIDATION
# ==========================================================

print("\n========== VALIDATION ==========")

model.eval()

val_correct = 0

val_total = 0

val_loss_total = 0.0

with torch.no_grad():

    for images, labels in val_loader:

        images = images.to(device)

        labels = labels.to(device)

        outputs = model(images)

        loss = criterion(outputs, labels)

        val_loss_total += loss.item()

        _, predicted = torch.max(outputs, 1)

        val_total += labels.size(0)

        val_correct += (predicted == labels).sum().item()


val_accuracy = 100 * val_correct / val_total

val_loss = val_loss_total / len(val_loader)

print("Validation loss:", round(val_loss, 4))

print("Validation accuracy:", round(val_accuracy, 2), "%")


# ==========================================================
# 9. TEST MODEL
# ==========================================================

print("\n========== TESTING MODEL ==========")

model.eval()

all_predictions = []

all_labels = []

test_correct = 0

test_total = 0

with torch.no_grad():

    for images, labels in test_loader:

        images = images.to(device)

        labels = labels.to(device)

        outputs = model(images)

        _, predicted = torch.max(outputs, 1)

        test_total += labels.size(0)

        test_correct += (predicted == labels).sum().item()

        all_predictions.extend(predicted.cpu().numpy())

        all_labels.extend(labels.cpu().numpy())


test_accuracy = 100 * test_correct / test_total

print("\nTest Accuracy:", round(test_accuracy, 2), "%")

print("Correct predictions:", test_correct)

print("Total test images:", test_total)


# ==========================================================
# 10. SAVE MODEL
# ==========================================================

model_path = "saved_model/cifar10_model.pth"

torch.save(

    model.state_dict(),

    model_path

)

print("\nModel saved successfully:", model_path)


# ==========================================================
# 11. TRAINING LOSS GRAPH
# ==========================================================

plt.figure(figsize=(9, 5))

plt.plot(

    range(1, len(train_losses) + 1),

    train_losses,

    color="blue",

    label="Training Loss"

)

plt.xlabel("Epoch")

plt.ylabel("Cross Entropy Loss")

plt.title("CNN Training Loss")

plt.legend()

plt.grid(True)

plt.tight_layout()

plt.savefig("outputs/training_loss.png")

plt.show()


# ==========================================================
# 12. CONFUSION MATRIX
# ==========================================================

cm = confusion_matrix(

    all_labels,

    all_predictions,

    labels=list(range(NUM_CLASSES))

)

display = ConfusionMatrixDisplay(

    confusion_matrix=cm,

    display_labels=classes

)

display.plot(

    cmap="Blues",

    xticks_rotation=45

)

plt.title("CIFAR-10 Confusion Matrix")

plt.tight_layout()

plt.savefig("outputs/confusion_matrix.png")

plt.show()


# ==========================================================
# 13. PREDICT YOUR OWN IMAGE
# ==========================================================

print("\n========== IMAGE PREDICTION ==========")

while True:

    image_path = input(

        "\nEnter image file path (or type exit): "

    ).strip().strip('"')

    if image_path.lower() == "exit":

        print("Thank you for using the classifier!")

        break

    try:

        image = Image.open(image_path).convert("RGB")

        image_tensor = transform(image)

        image_tensor = image_tensor.unsqueeze(0).to(device)

        model.eval()

        with torch.no_grad():

            output = model(image_tensor)

            probabilities = torch.softmax(output, dim=1)

            confidence, predicted_class = torch.max(
                probabilities, 1
            )

        class_name = classes[predicted_class.item()]

        confidence_value = confidence.item() * 100

        print("\n========== PREDICTION RESULT ==========")

        print("Predicted class:", class_name)

        print("Confidence:", round(confidence_value, 2), "%")

        print("======================================")

        plt.imshow(image)

        plt.title(

            f"Prediction: {class_name} "

            f"({confidence_value:.2f}%)"

        )

        plt.axis("off")

        plt.show()

    except FileNotFoundError:

        print("Image file not found. Check the file path.")

    except Exception as error:

        print("Error:", error)


print("\nProject completed successfully!")
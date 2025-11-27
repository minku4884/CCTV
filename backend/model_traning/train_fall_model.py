import os
from pathlib import Path

import torch
from torch import nn, optim
from torch.utils.data import DataLoader
from torchvision import datasets, transforms, models

# ==================== 설정 ====================
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
BATCH_SIZE = 32
NUM_EPOCHS = 10
LR = 1e-4
NUM_WORKERS = 0  # 윈도우면 0이 안전

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data_fall"   # data_fall/train, data_fall/val


# ==================== DataLoader ====================
def get_dataloaders():
    # 학습용: 데이터 증가(회전, 좌우반전 등)
    train_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(10),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],  # ImageNet mean/std
            std=[0.229, 0.224, 0.225],
        ),
    ])

    # 검증용: augmentation 없이
    val_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225],
        ),
    ])

    train_dataset = datasets.ImageFolder(DATA_DIR / "train", transform=train_transform)
    val_dataset = datasets.ImageFolder(DATA_DIR / "val", transform=val_transform)

    train_loader = DataLoader(
        train_dataset,
        batch_size=BATCH_SIZE,
        shuffle=True,
        num_workers=NUM_WORKERS,
    )
    val_loader = DataLoader(
        val_dataset,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=NUM_WORKERS,
    )

    return train_loader, val_loader, train_dataset.classes


# ==================== 모델 정의 ====================
def build_model(num_classes: int = 2):
    # ImageNet으로 미리 학습된 ResNet18 사용 (Transfer Learning)
    try:
        weights = models.ResNet18_Weights.IMAGENET1K_V1
        model = models.resnet18(weights=weights)
    except AttributeError:
        # torchvision 버전이 낮을 때
        model = models.resnet18(pretrained=True)

    in_features = model.fc.in_features

    # 이진 분류(낙상 / 정상)
    model.fc = nn.Linear(in_features, num_classes)

    return model


# ==================== 학습 / 평가 루프 ====================
def train_one_epoch(model, loader, criterion, optimizer):
    model.train()
    running_loss = 0.0
    running_correct = 0
    total = 0

    for images, labels in loader:
        images = images.to(DEVICE)
        labels = labels.to(DEVICE)

        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()

        running_loss += loss.item() * images.size(0)

        preds = outputs.argmax(dim=1)
        running_correct += (preds == labels).sum().item()
        total += labels.size(0)

    epoch_loss = running_loss / total
    epoch_acc = running_correct / total

    return epoch_loss, epoch_acc


def eval_one_epoch(model, loader, criterion):
    model.eval()
    running_loss = 0.0
    running_correct = 0
    total = 0

    with torch.no_grad():
        for images, labels in loader:
            images = images.to(DEVICE)
            labels = labels.to(DEVICE)

            outputs = model(images)
            loss = criterion(outputs, labels)

            running_loss += loss.item() * images.size(0)
            preds = outputs.argmax(dim=1)
            running_correct += (preds == labels).sum().item()
            total += labels.size(0)

    epoch_loss = running_loss / total
    epoch_acc = running_correct / total

    return epoch_loss, epoch_acc


# ==================== main ====================
def main():
    train_loader, val_loader, classes = get_dataloaders()
    print("클래스 라벨:", classes)  # 예: ['fall', 'normal']

    model = build_model(num_classes=len(classes)).to(DEVICE)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=LR)

    best_val_acc = 0.0
    # 모델은 backend 폴더에 저장 (FastAPI에서 쓰기 좋게)
    save_path = BASE_DIR.parent / "fall_model.pt"

    for epoch in range(1, NUM_EPOCHS + 1):
        train_loss, train_acc = train_one_epoch(model, train_loader, criterion, optimizer)
        val_loss, val_acc = eval_one_epoch(model, val_loader, criterion)

        print(
            f"[{epoch}/{NUM_EPOCHS}] "
            f"train_loss={train_loss:.4f}, train_acc={train_acc:.4f}, "
            f"val_loss={val_loss:.4f}, val_acc={val_acc:.4f}"
        )

        # 검증 정확도 최고 갱신 시 저장
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            torch.save(
                {
                    "model_state_dict": model.state_dict(),
                    "classes": classes,
                },
                save_path,
            )
            print(f"※ 새 베스트 모델 저장: {save_path} (val_acc={val_acc:.4f})")

    print("학습 완료. 최종 best val_acc:", best_val_acc)


if __name__ == "__main__":
    main()

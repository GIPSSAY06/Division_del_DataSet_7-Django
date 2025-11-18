# processor/views.py
from django.shortcuts import render
import pandas as pd
import arff
import matplotlib.pyplot as plt
import io
import base64
from sklearn.model_selection import train_test_split
import os
from django.conf import settings

def train_val_test_split(df, rstate=42, shuffle=True, stratify=None):
    strat = df[stratify] if stratify else None
    train_set, test_set = train_test_split(
        df, test_size=0.4, random_state=rstate, shuffle=shuffle, stratify=strat)
    strat = test_set[stratify] if stratify else None
    val_set, test_set = train_test_split(
        test_set, test_size=0.5, random_state=rstate, shuffle=shuffle, stratify=strat)
    return train_set, val_set, test_set

def home(request):
    # Ruta fija al archivo (cambia el nombre si tu archivo se llama diferente)
    file_path = os.path.join(settings.BASE_DIR, 'datasets', 'KDDTrain+.arff')

    # Cargar el dataset
    with open(file_path, 'r', encoding='utf-8') as f:
        data = arff.load(f)
    columns = [attr[0] for attr in data['attributes']]
    df = pd.DataFrame(data['data'], columns=columns)

    # Particionado estratificado
    train_set, val_set, test_set = train_val_test_split(df, stratify='protocol_type')

    # Longitudes
    lengths = {
        'total': len(df),
        'train': len(train_set),
        'val': len(val_set),
        'test': len(test_set),
    }

    # Histogramas 2x2
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    df["protocol_type"].hist(ax=axes[0,0], alpha=0.8, color='#1f77b4')
    axes[0,0].set_title('Dataset completo')
    train_set["protocol_type"].hist(ax=axes[0,1], alpha=0.8, color='#ff7f0e')
    axes[0,1].set_title('Train set')
    val_set["protocol_type"].hist(ax=axes[1,0], alpha=0.8, color='#2ca02c')
    axes[1,0].set_title('Validation set')
    test_set["protocol_type"].hist(ax=axes[1,1], alpha=0.8, color='#d62728')
    axes[1,1].set_title('Test set')
    plt.suptitle('Distribución estratificada de protocol_type', fontsize=16)
    plt.tight_layout()

    # Convertir a imagen base64
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=150, bbox_inches='tight')
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode('utf-8')
    plt.close(fig)

    context = {
        'lengths': lengths,
        'head_html': df.head(10).to_html(classes='table table-striped table-hover', index=False),
        'hist_img': img_base64,
        'filename': 'KDDTrain+.arff',
    }

    return render(request, 'results.html', context)
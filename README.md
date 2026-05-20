# VRM 仕様書 — 表情・動き制御の完全ガイド

[![License](https://img.shields.io/badge/license-VRM_PubLicense_1.0-blue)](https://vrm.dev/licenses/1.0/)
[![VRM Spec](https://img.shields.io/badge/VRM-1.0-green)](https://vrm.dev/vrm1/)

VRMファイルフォーマットの仕様を調査し、表情制御と動き制御の方法をまとめたドキュメント。
ブラウザでVRMをリアルタイムに表示しランダムに仕草を変えるサンプル付き。

## 目次

- [1. VRM とは](#1-vrm-)
- [2. ファイル構造](#2-ファイル構造)
- [3. VRM 1.0 の拡張機能](#3-vrm-10-の拡張機能)
- [4. Humanoid（ヒューマノイド）](#4-humanoidヒューマノイド)
- [5. Meta（モデル情報）](#5-metaモデル情報)
- [6. 表情（Expressions）の制御](#6-表情expressionsの制御)
- [7. 視線（LookAt）制御](#7-視線lookat-control)
- [8. 物理演算（SpringBone）](#8-物理演算springbone)
- [9. トゥーンマテリアル（MToon）](#9-トゥーンマテリアルmtoon)
- [10. VRM パブリックライセンス](#10-vrm-publlicライセンス)
- [11. サンプルコード](#11-サンプルコード)
- [12. リソース](#12-リソース)

---

## 1. VRM とは

VRM は **glTF 2.0 (GLBバイナリ)** をベースとした、**VR アプリケーション向けの 3D
ヒューマノイドアバターファイルフォーマット** です。ファイル拡張子は `.vrm`
（実態は `.glb` に VRM 拡張メタデータを付加したもの）。

| プロパティ | 値 |
|---|---|
| ベースフォーマット | glTF 2.0 (GLB) |
| 座標系 | 右手系・Y-up |
| 単位 | メートル |
| モデル前方 | `-Z` 軸 |
| 初期ポーズ | T-Pose |
| ボーンスケール | 1.0（均一な正のスケールのみ） |
| モデル位置 | シーン原点 `(0, 0, 0)` |

### VRM 0.x vs VRM 1.0

| 項目 | VRM 0.x（非推奨） | VRM 1.0（現行 2022/09） |
|---|---|---|
| 構成 | 単一 `extensions.VRM` | モジュール型 `VRMC_` プレフィックス |
| 表情 | `blendShapeMaster` | `expressions` |
| 視線 | `firstPerson` 内包 | 独立 `lookAt` |
| 物理演算 | `secondaryAnimation` | `VRMC_springBone` 独立 |
| マテリアル | 内包 | `VRMC_materials_mtoon` 独立 |

---

## 2. ファイル構造

```json
{
  "accessors": [...],
  "animation": [],
  "asset": {"version": "2.0"},
  "buffer": [...],
  "extensions": {
    "VRMC_vrm": {
      "specVersion": "1.0",
      "humanoid": { ... },
      "meta": { ... },
      "expressions": { ... },
      "lookAt": { ... },
      "firstPerson": { ... }
    },
    "VRMC_springBone": { ... },
    "VRMC_materials_mtoon": { ... }
  },
  "extensionsUsed": ["VRMC_vrm", "VRMC_springBone", "VRMC_materials_mtoon"],
  "meshes": [...],
  "nodes": [...],
  "scene": 0,
  "skins": [...],
  "textures": [...]
}
```

---

## 3. VRM 1.0 の必須コンポーネント

### Humanoid（必須）

glTFノードを標準ボーン名にマッピング。必須の骨が全て含まれる必要がある。

### Meta（必須）

モデル名、作者、ライセンス情報を定義。

---

## 4. Humanoid（ヒューマノイド）

### ボーンマッピング一覧

`HumanBodyBones` Enum に基づく。

| HumanBodyBones | VRM Key |
|---|---|
| Hips | `hips` |
| Spine | `spine` |
| Chest | `chest` |
| UpperChest | `upperChest` |
| Neck | `neck` |
| Head | `head` |
| LeftEye / RightEye | `leftEye` / `rightEye` |
| Jaw | `jaw` |
| LeftShoulder | `leftShoulder` |
| LeftUpperArm | `leftUpperArm` |
| LeftLowerArm | `leftLowerArm` |
| LeftHand | `leftHand` |
| LeftThumbProximal | `leftThumbProximal` |
| ... | ... |
| LeftUpperLeg / LowerLeg / Foot / Toes | `leftUpperLeg` / ... |
| RightUpperLeg / ... | `rightUpperLeg` / ... |

### T-Pose の基準

- 腕は水平に広げる
- 掌は下向き（Y-軸方向を向く）
- 親指は XZ 面で 45 度（上から見た角度）

### 実行順序

1. Humanoid/LookAt
2. Expressions
3. Constraints
4. SpringBone

### 注意事項

- スケールは使えない！VRM スケールは1.0。
- 初期状態は0回転。ポーズはボーンの回転値で表現される。
- glTF Scene root を動かす。ボーンを動かすのではない。

---

## 5. Meta（モデル情報）

| Field | Type | Required | 説明 |
|---|---|---|---|
| `allowedUserName` | enum | 要 | `yes`, `everyone`, `allowRedistribution`, `disallow`, `onlyAuthor`, `separateLicense` |
| `uploadAvatarVersion` | enum | 要 | `0`, `v1` |
| `uploadLicenseCategory` | enum | 要 | `allowed`, `disallowed`, `allowRedistribution`, `disallow`, `separateContract` |
| `version` | string | | モデルのバージョン |
| `author` | string | | 作者名 |
| `contactInformation` | string | | コンタクト情報 |
| `name` | string | | モデル名 |
| `reference` | string | | 参照URL |

---

## 6. 表情（Expressions）の制御

VRM 1.0 の表情は、**BlendShape (MorphTarget)** と **Material multi-target**
を結合した仕組み。

### Universal Presets（11種類）

全 VRM モデルで同じ名前で扱える表情。

| Preset Name | Binding Name | Output | 説明 |
|---|---|---|---|
| `happy` | `Expression03` | multiply | 嬉しい |
| `angry` | `Expression01` | multiply | 怒り |
| `sad` | `Expression02` | multiply | 悲しみ |
| `joy` | `Expression04` | multiply | 喜び |
| `surprised` | `Expression05` | multiply | 驚き |
| `normal` | `Expression10` | multiply | 無表情 |
| `a` | `Expression06` | multiply | 口 "ア" |
| `i` | `Expression07` | multiply | 口 "イ" |
| `u` | `Expression08` | multiply | 口 "ウ" |
| `e` | `Expression09` | multiply | 口 "エ" |
| `o` | `Expression12` | multiply | 口 "オ" |

### Custom Presets

`presets[].name` が `"Custom"` の表情。独自の名前で定義できる。

```json
{
  "expressions": {
    "presets": [
      {
        "name": "Custom",
        "output": "add",
        "bindMembers": [...]
      }
    ]
  }
}
```

出力モード: `multiply`（乗算加重）または `add`（加算）。

### LipSync の仕組み

リップシンクは音声から自動的に表情を変化させる仕組み。

```python
# リップシンクの設定
vrm.expressions['a'].outputValueMultiplier = 0.8
vrm.expressions['a'].preMin = 0.3
vrm.expressions['a'].preMax = 0.8

# 音声レベルから表情値へのマッピング
volume = 0.6  # 音声レベル (0.0 ~ 1.0)
for preset in vrm.expressions.lipSyncPresets:
    if preset.preMin <= volume <= preset.preMax:
        t = (volume - preset.preMin)
        preset.weight = t * preset.outputValueMultiplier
        break
```

### Expression API (Python 例)

```python
from pyuvm import VRMReader

vrm = VRMReader('models/Seed-san.vrm')

for preset in vrm.expressions.presets:
    print(f'{preset.name}: weight={preset.weight}')

vrm.expressions['happy'].weight = 1.0
vrm.expressions.reset()
```

---

## 7. 視線（LookAt）制御

目の回転をベクトルから自動計算。

```json
{
  "lookAt": {
    "type": "vendor_specific",
    "eyeL": {"x": 0, "y": 0, "z": -1},
    "eyeR": {"x": 0, "y": 0, "z": -1},
    "offsetX:Z": [0.1, 0],
    "rotationAngleX:Z": [0, 0],
    "range": 0.5
  }
}
```

| パラメータ | 説明 |
|---|---|
| `offsetX:Y:Z` | 眼球のオフセット（左右瞳の中央） |
| `rotationAngleX:Y:Z` | 眼球の回転（左右瞳の中央） |
| `eyeL` | 左目の回転ベクトル |
| `eyeR` | 右目の回転ベクトル |
| `range` | 眼球の可動範囲（0:最小, 1:最大） |

---

## 8. 物理演算（SpringBone）

髪・衣装などの揺れをシミュレーション。

```json
{
  "springs": [
    {
      "name": "hair_back",
      "center": {"node": 3},
      "hitRadius": 1.0,
      "nodes": [
        {
          "position": {"x": 0, "y": 1.5, "z": 0},
          "parent": {"node": 5, "weight": 1},
          "stiffness": 200,
          "dragForce": 0.5,
          "gravityPower": 1,
          "gravityDir": {"x": 0, "y": -1, "z": 0},
          "internodeDist": 0.5
        }
      ],
      "colliders": [
        {
          "name": "body_collider",
          "node": 1
        }
      ]
    }
  ]
}
```

| パラメータ | 説明 | 既定値 |
|---|---|---|
| `stiffness` | 剛性（大きいほど硬く、小さいほど柔らかく揺れる） | 100 |
| `dragForce` | 抵抗力（0:永遠に揺れる, 1:即座に止まる） | 0.5 |
| `gravityPower` | 重力のパワー | 1 |
| `gravityDir` | 重力ベクトル | (0, -1, 0) |
| `hitRadius` | コライダの判定半径 | 0.5 |
| `center` | 揺れの基点 | |
| `nodes` | 配列で階層構造（親→子の順で物理演算） | |

### Collider

```json
{
  "name": "head_collider",
  "shape": {"type": "sphere", "offset": {"x": 0, "y": 0, "z": 0}, "radius": 0.3}
}
```

コライダグループで衝突判定をグループ分けできる（同じグループ内では衝突しない）。

---

## 9. トゥーンマテリアル（MToon）

VRM 特有のトゥーンシェーディングマテリアル。

| Parameter | Type | 説明 |
|---|---|---|
| `baseColor` | float[3] | 基底色 |
| `opacity` | float | 透明度 (0:透明 ~ 1:不透明) |
| `shadingShift` | float | ライティングの適用範囲 (0:トゥーン, 1:PBR) |
| `shadingToony` | float | トゥーン感 (0:PBR, 1:極端なトゥーン) |
| `giConstForce` | float | GI の補正 |
| `bumpScale` | float | ノーマルマップの高さ |
| `matcap` | int | MATCAP マップ |
| `rimColor` | float[3] | リムライトの色 |
| `rimLiteForce` | float | リムライトのパワー |
| `emissive` | float[3] | 発光色 |
| `emissiveMultiplier` | float | 発光倍率 |
| `outlineWidthMode` | int | アウトラインの幅モード |
| `outlineWidth` | float | アウトラインの幅 |

---

## 10. VRM パブリックライセンス

アバターの人格に関する許諾を考慮した、VRM 独自のライセンス。
詳細は [https://vrm.dev/licenses/1.0/](https://vrm.dev/licenses/1.0/) を参照。

---

## 11. サンプルコード

### 11.1 VRM をブラウザで表示 + ランダム仕草

このリポジトリの `browser_vrm_dance.py` を実行すると、
ブラウザで Seed-san を表示し、ランダムに表情・仕草を変化する。

```bash
python browser_vrm_dance.py
```

**機能:**
- ランダムな表情（happy, angry, sad, joy, surprised）
- リップシンク（a, i, u, e, o）
- ランダムな頭の回転
- リアルタイムの物理演算（SpringBone）
- Orbit カメラ（マウスドラッグで回転）

**操作:**
- 左クリック + ドラッグ: カメラ回転
- 右クリック + ドラッグ: カメラ平移
- スクロール: スケール

### 11.2 VRM データのダウンロード

公式サンプルモデル（Seed-san）のDL:

```bash
curl -L -o models/Seed-san.vrm \
  https://raw.githubusercontent.com/vrm-c/vrm-specification/master/samples/Seed-san/vrm/Seed-san.vrm
```

---

## 12. リソース

- **公式リポジトリ**: <https://github.com/vrm-c/vrm-specification>
- **仕様書（VRM 1.0）**: <https://vrm.dev/vrm1/>
- **UniVRM（Unity SDK）**: <https://github.com/vrm-c/UniVRM>
- **Three VRM（ブラウザ SDK）**: <https://three-vrm.dev/>
- **サンプルモデル**: <https://github.com/vrm-c/vrm-specification/tree/master/samples>
- **VRM 公式サイト**: <https://vrm.dev/>
- **VRM パブリックライセンス**: <https://vrm.dev/licenses/1.0/>
- **VRM 仕様書の全コンポーネント**: <https://github.com/vrm-c/vrm-specification/tree/master/specification>

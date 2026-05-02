# 基本設計 - System Architecture & Component Design

## 概要

基本設計フェーズでは、要件フェーズで定義された機能（F1～F9）を、**製品レベルのコンポーネント**に分解し、ハードウェアとソフトウェアの相互作用を設計する。

---

## 1. ハードウェアコンポーネント図

### ブロック図（block_diagram.md 参照）

```
[Power] --5V--> [Raspberry Pi 4B] <--> [SCD41 Sensor (I2C)]
                      |
                      +--SPI--> [2.9inch e-Paper]
                      |
                      +--GPIO--> [Passive Buzzer]
```

### コンポーネント詳細

| コンポーネント | 説明 | インターフェース | 関連機能 |
|-------------|------|----------|--------|
| **Raspberry Pi 4B** | メインCPU、Linux OS | — | F5, F7, F8, F9 |
| **SCD41 Sensor** | CO2/温度/湿度センサー | I2C（GPIO 2/3） | F1 |
| **2.9inch e-Paper** | ディスプレイ（296×128 pixel） | SPI（GPIO 10/11/8/25/17/24） | F3, F6 |
| **Passive Buzzer** | 音声警告 | GPIO（GPIO 4、直接駆動） | F4 |
| **Mobile Battery** | USB Type-C 5V 電源 | USB | Power Supply |

---

## 2. ソフトウェアコンポーネント構成

### 主要コンポーネント（機能単位）

```
┌─────────────────────────────────────────────────┐
│          EnvironmentMonitor (F5)                │  メインループ・統括
│     周期実行：1s監視、5s読取、60s表示          │
└─────────────────────────────────────────────────┘
    │
    ├─── SensorDriver (F1)
    │    └─ SCD41 から I2C 経由でデータ読取（Sensirion official lib）
    │       ライブラリ：sensirion-i2c-scd4x (CRC検証、自動ポーリング機構)
    │       出力：CO2(ppm), Temp(°C), Humidity(%)
    │
    ├─── ThresholdChecker (F2)
    │    └─ センサーデータと閾値を比較
    │       出力：アラートフラグ、レベル
    │
    ├─── DisplayDriver (F3, F6)
    │    └─ e-Paper に UI 描画＋スリープ制御
    │       入力：センサーデータ、アラートフラグ
    │
    ├─── AlarmManager (F4)
    │    └─ ブザー駆動（GPIO）
    │       入力：アラートフラグ
    │
    ├─── ConfigManager (F8)
    │    └─ config/settings.py から設定値供給
    │       出力：GPIO ピン、閾値、測定間隔
    │
    ├─── Logger (F9)
    │    └─ ログ出力（stdout/ファイル）
    │
    └─── Initializer (F7)
         └─ 起動時：I2C/SPI/GPIO 初期化
```

### コンポーネント間の依存関係

```
Initializer (F7)
├─ I2C バス初期化
├─ SPI バス初期化
├─ GPIO 初期化
└─ センサー・デバイス確認

EnvironmentMonitor (F5) ←─ ConfigManager (F8)
├─ SensorDriver (F1) ──→ Raw Data
│  └─ CO2, Temp, Humidity
│
├─ ThresholdChecker (F2) ←─ SensorDriver 出力
│  └─ Alert Flag
│
├─ DisplayDriver (F3) ←─ SensorDriver + ThresholdChecker
│  └─ Render & SPI Transfer
│
├─ AlarmManager (F4) ←─ ThresholdChecker
│  └─ GPIO Control
│
├─ Logger (F9) ←─ 全コンポーネント
│  └─ Logging
│
└─ (F6: DisplayDriver 内で自動実行)
   └─ e-Paper Sleep
```

---

## 3. コンポーネント仕様（基本レベル）

### SensorDriver
- **責務**: SCD41 からのデータ読取（Sensirion 公式ライブラリを使用）
- **ライブラリ**: `sensirion-i2c-scd4x` (PyPI official driver)
- **入力**: I2C バス（Bus 1, Address 0x62）
- **出力**: dict { 'co2_ppm': int, 'temperature_c': float, 'humidity_percent': float, 'timestamp': float }
- **周期**: 5秒 (マイクロ周期; 内部ポーリング機構で 100ms ごとにデータ準備確認)
- **実装仕様**:
  - CRC-8 (0x31 polynomial) を用いた I2C データ整合性検証
  - Periodic Measurement Mode で連続測定
  - `get_data_ready_status()` による自動ポーリング（タイムアウト 10秒）
  - `get_data()` は準備完了時のデータを返す；準備未完了時は None を返す
- **制約**: I2C Speed 400kHz, SCD41 は 1～60秒間隔で測定可能

### ThresholdChecker
- **責務**: CO2 値の判定
- **入力**: CO2 濃度(ppm)、閾値定義
- **出力**: Alert Flag (bool), Alert Level (str: 'NORMAL', 'WARNING', 'CRITICAL')
- **判定基準**:
  - < 800: NORMAL（アイコン表示のみ）
  - 800-1000: WARNING（通常レイアウト）
  - > 1000: CRITICAL（アラートレイアウト + ブザー）

### DisplayDriver
- **責務**: e-Paper へのレンダリング・描画
- **入力**: センサーデータ（dict）、アラートレベル
- **出力**: SPI（Bus 0）経由での画像転送
- **ディスプレイ仕様**: 296×128 ピクセル（横長、グレースケール）
- **レイアウト**:
  - **通常時**（CO2 < 1000ppm）：
    - 3列均等配置（各列幅 98.67px）
    - 各列に80×80ピクセルのBMPアイコン（CO2/温度/湿度）
    - アイコン配置：垂直方向は中央揃え
    - テキスト：下部に行動指示（デフォルトフォント、小～中サイズ）
  - **アラート時**（CO2 ≥ 1000ppm）：
    - 画面中央に80×80ピクセルのBMPアイコン（co2_alert.bmp）
    - テキスト：下部に強調表示（18pt太字フォント）
    - 例：「CO2: 1200ppm - VENTILATE!」
- **アイコン形式**: BMP 80×80ピクセル、グレースケール、RGBA対応
- **更新周期**: 60秒
- **スリープ**: 更新後、e-Paper を低消費電力スリープへ

### AlarmManager
- **責務**: ブザー制御（Passive Buzzer、GPIO HIGH/LOW）
- **入力**: アラートレベル
- **出力**: GPIO 4（High/Low）
- **動作**:
  - CRITICAL: 500ms ビープ × 3回、200ms 間隔
  - WARNING: 500ms ビープ × 2回、200ms 間隔
  - NORMAL: 無音

### EnvironmentMonitor
- **責務**: メインループ・統括処理
- **実行流**:
  1. 起動：Initializer 呼び出し
  2. ループ（1秒周期）:
     - 5秒ごと: SensorDriver で読取
     - 毎回: ThresholdChecker で判定
     - 60秒ごと: DisplayDriver で表示 + e-Paper Sleep
     - アラート時: AlarmManager で音声警告
     - 全体: Logger でログ記録

---

## 4. データフロー

```
システム起動
    ↓
[F7] Initializer
    ├─ I2C/SPI/GPIO 初期化
    ├─ SCD41 確認
    └─ Ready 状態
    ↓
[F8] ConfigManager
    └─ GPIO ピン、閾値、間隔を読取
    ↓
[F5] EnvironmentMonitor メインループ開始
    ├─ 1秒ごと監視
    │
    ├─ 5秒周期（自動）
    │  └─ [F1] SensorDriver
    │     └─ I2C → SCD41
    │        └─ Raw Data（CO2, Temp, Hum）
    │
    ├─ 毎回実行
    │  └─ [F2] ThresholdChecker
    │     └─ Alert Flag 生成
    │
    ├─ 60秒周期
    │  ├─ [F3] DisplayDriver
    │  │  ├─ レイアウト選択（通常/アラート）
    │  │  ├─ Pillow で描画
    │  │  └─ SPI → e-Paper
    │  │
    │  └─ [F6] e-Paper スリープ
    │     └─ GPIO RST 制御
    │
    ├─ アラート時（CO2 > 1000ppm）
    │  └─ [F4] AlarmManager
    │     └─ GPIO 4 → Buzzer（3 beeps, 500ms each）
    │
    └─ 全体
       └─ [F9] Logger
          └─ stdout + ファイル出力
```

---

## 5. インターフェース定義（概要）

| コンポーネント | メソッド | 入力 | 出力 | 説明 |
|-------------|---------|------|------|------|
| **SensorDriver** | `get_data(timeout=10)` | — | `dict{co2_ppm, temperature_c, humidity_percent, timestamp}` | SCD41 から I2C 経由でセンサーデータ読取（自動ポーリング、Sensirion lib使用） |
| **ThresholdChecker** | `check(co2_ppm)` | `int` | `tuple(bool, str)` | CO2 値を閾値と比較；(alert_flag, level) を返す |
| **DisplayDriver** | `render_normal(data, level)` | `dict, str` | — | 通常時レイアウト（3列80×80BMP + テキスト）を e-Paper に描画 |
| **DisplayDriver** | `render_alert(level, reason)` | `str, str` | — | アラート時レイアウト（中央80×80BMP + 18pt強調テキスト）を e-Paper に描画 |
| **DisplayDriver** | `sleep()` | — | — | e-Paper をスリープ状態に遷移 |
| **AlarmManager** | `trigger_alert(level)` | `str` | — | アラートレベルに応じてブザー駆動 |
| **AlarmManager** | `stop()` | — | — | ブザーを停止 |
| **EnvironmentMonitor** | `run()` | — | — (無限ループ) | メインループを実行 |

---

## 6. 次フェーズへの移行

基本設計は、**詳細設計フェーズ**で以下のように展開される：

1. **詳細クラス図**（class_diagram.md）
   - 各コンポーネント → Python クラス定義
   - メソッド、属性の詳細化

2. **状態遷移図**（state_machine.md）
   - EnvironmentMonitor のメインループ状態
   - 各遷移条件の明確化

3. **シーケンス図**（sequence_diagram.md）
   - 主要フロー（起動→読取→判定→表示）の時系列
   - オブジェクト間の相互作用

---

## 7. 基本設計フェーズの承認基準

- [ ] block_diagram.md がすべてのハードウェアコンポーネントをカバーしているか
- [ ] 各コンポーネントが要件フェーズの機能（F1～F9）に対応しているか
- [ ] コンポーネント間の依存関係が明確か
- [ ] インターフェース定義が十分か
- [ ] 詳細設計へ遷移可能な状態か

**承認者署名**：＿＿＿＿＿＿＿ **日付**：＿＿年＿＿月＿＿日

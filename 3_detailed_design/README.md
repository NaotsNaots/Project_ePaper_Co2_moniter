# 詳細設計 - Detailed Design Specifications

## 概要

詳細設計フェーズでは、基本設計を**コーディングレベルまで落とし込む**。クラス定義、メソッド仕様、状態遷移、オブジェクト相互作用を完全に規定する。

本ドキュメントが、**コードレビュー時の基準**となる。

---

## 成果物

| ドキュメント | ファイル | 目的 |
|------------|---------|------|
| **クラス図（詳細）** | `class_diagram.md` | 全クラス・メソッド・属性を規定；実装のベース |
| **状態遷移図** | `state_machine.md` | メインループの状態フロー；制御フロー検証基準 |
| **シーケンス図** | `sequence_diagram.md` | オブジェクト相互作用の時系列；動作検証基準 |

---

## クラス設計概要

```
EnvironmentMonitor（メイン）
├─ SensorDriver（SCD41読取）
├─ ThresholdChecker（閾値判定）
├─ DisplayDriver（e-Paper表示）
├─ AlarmManager（ブザー）
├─ Logger（ログ）
└─ ConfigManager（設定）
```

**主要な責任分割**:
- **SensorDriver**: I2C 経由でセンサーデータを読取
- **ThresholdChecker**: CO2 値を判定し、アラートレベル決定
- **DisplayDriver**: 判定結果をアイコン+テキストで e-Paper に描画
- **AlarmManager**: アラートレベルに応じてブザー駆動
- **EnvironmentMonitor**: 上記を周期実行

---

## SensorDriver 実装詳細

### ライブラリ選定
- **library**: `sensirion-i2c-scd4x` (PyPI official Sensirion driver)
- **理由**: 公式サポート、CRC検証による通信信頼性、定期測定モードの自動管理

### クラス実装要件
```python
from sensirion_i2c_driver import LinuxI2cTransceiver, I2cConnection, CrcCalculator
from sensirion_driver_adapters.i2c_adapter.i2c_channel import I2cChannel
from sensirion_i2c_scd4x.device import Scd4xDevice

class SensorDriver:
    def __init__(self, i2c_bus=None, i2c_address=None):
        # i2c_bus デフォルト: 1, i2c_address デフォルト: 0x62
        # LinuxI2cTransceiver でデバイスファイル接続
        # Scd4xDevice を初期化（CRC設定: 0x31 polynomial）
    
    def get_data(self, timeout=10) -> dict:
        # get_data_ready_status() をポーリング（最大 timeout 秒）
        # 準備完了時: read_measurement() で CO2, Temperature, Humidity を取得
        # 返却: {'co2_ppm': int, 'temperature_c': float, 'humidity_percent': float, 'timestamp': float}
    
    def start_measurement(self):
        # wake_up() → stop_periodic_measurement() → start_periodic_measurement()
        # エラーハンドリング、ログ出力必須
    
    def stop_measurement(self):
        # stop_periodic_measurement() で測定停止
        # エラーハンドリング、ログ出力必須
```

### 通信仕様
- **I2C Address**: 0x62 (固定)
- **I2C Bus**: 1 (Raspberry Pi 標準)
- **I2C Speed**: 400 kHz (config.settings.I2C_SPEED)
- **CRC Polynomial**: 0x31 (Sensirion 標準)
- **Data Ready Polling**: 100ms 周期、10秒タイムアウト
- **Measurement Interval**: 5秒（設定で調整可）

---

## 実装フェーズへの移行基準

詳細設計承認後、実装を開始：

1. **src/config_manager.py** → settings.py 読取
2. **src/logger.py** → ログ機構
3. **src/system_initializer.py** → I2C/SPI/GPIO 初期化
4. **src/sensor_driver.py** → SCD41 読取
5. **src/threshold_checker.py** → CO2 判定
6. **src/display_driver.py** → e-Paper 描画
7. **src/alarm_manager.py** → ブザー駆動
8. **src/co2_monitor.py** → EnvironmentMonitor（メインループ）
9. **src/main.py** → エントリーポイント

---

## コードレビュー基準

実装後、以下の基準で確認：

- [ ] クラス図のすべてのメソッドが実装されているか
- [ ] メソッドシグネチャが仕様と一致するか
- [ ] 状態遷移図のすべての状態遷移が実装されているか
- [ ] シーケンス図のすべてのメソッド呼び出しが実装されているか
- [ ] エラーハンドリングが明確か
- [ ] ログ出力が適切か

**承認者署名**：＿＿＿＿＿＿＿ **日付**：＿＿年＿＿月＿＿日

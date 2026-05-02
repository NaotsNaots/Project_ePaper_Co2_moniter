# ハードウェア公式ドキュメント索引

このフォルダは、本プロジェクトで使用する機器の**メーカー公式・準公式の一次情報**へのリンクをひとまとめにしたものです。  
ピン配置やバス番号はプロジェクト固有のため、配線の正ではなく **`1_requirements/hardware_spec.md`** とあわせて参照してください。

PDF の URL はメーカー側の更新で変わることがあります。**リンク切れのときは各製品ページから最新 PDF を取得**してください。

---

## Raspberry Pi（プラットフォーム）

| 説明 | URL |
|------|-----|
| Raspberry Pi 公式ドキュメント（トップ） | https://www.raspberrypi.com/documentation/ |
| Raspberry Pi OS（ソフトウェア） | https://www.raspberrypi.com/documentation/computers/os.html |
| GPIO（概要・ピン機能の説明） | https://www.raspberrypi.com/documentation/computers/raspberry-pi.html |
| SPI（ハードウェア SPI） | https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#spi |
| I2C | https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#i2c |

### ピン番号の確認（GPIO / BCM）

| 説明 | URL |
|------|-----|
| GPIO Pinout（第三者サイト・実務で広く使われるピンアウト） | https://pinout.xyz/ |

---

## Sensirion SCD41（CO₂・温度・湿度、I²C）

本プロジェクトでは **I²C Bus 1、アドレス `0x62`** を使用（`hardware_spec.md`）。

| 説明 | URL |
|------|-----|
| SCD41 製品ページ（Sensirion） | https://sensirion.com/products/catalog/SCD41 |
| SCD4x データシート（PDF・SCD40/41 共通。製品ページからも入手可） | https://sensirion.com/media/documents/E0F04247/631EF271/CD_DS_SCD40_SCD41_Datasheet_D1.pdf |

### ドライバ・サンプル（参考）

| 説明 | URL |
|------|-----|
| Sensirion GitHub（センサー向けオープンソース一式） | https://github.com/Sensirion |

Linux 上で Python から I²C を触る場合、`smbus2` 等の利用が一般的です（実装は `4_implementation` を参照）。

---

## Waveshare 2.9inch e-Paper Module（296×128、SPI）

本プロジェクト仕様は **296×128、SPI Bus 0 / CE0**（`hardware_spec.md`、`config/settings.py`）。

| 説明 | URL |
|------|-----|
| 製品ページ（Waveshare） | https://www.waveshare.com/2.9inch-e-Paper-Module.htm |
| Wiki（配線・サンプル・V1/V2 の注意） | https://www.waveshare.com/wiki/2.9inch_e-Paper_Module |
| Wiki（マニュアル・仕様の詳細） | https://www.waveshare.com/wiki/2.9inch_e-Paper_Module_Manual |
| パネル／モジュールデータシート（PDF） | https://www.waveshare.com/w/upload/e/e6/2.9inch_e-Paper_Datasheet.pdf |

実装では **Waveshare の `waveshare_epd`（例: `epd2in9_V2`）** を利用する想定です。Wiki の「Resources / Demo」から入手したライブラリとバージョンを揃えてください。

---

## ブザー（パッシブ・ピエゾ、GPIO）

仕様上は **GPIO 4 を HIGH で駆動**（単純 ON/OFF、`hardware_spec.md`）。

汎用ピエゾ素子単体にメーカー固有の「データシート必須」というより、**定格電圧・消費電流・共振周波数**を記載した入手先の PDF があれば十分です。  
GPIO の電流駆動能力・限流抵抗の要否は、**実際に使った素子の定格**と Raspberry Pi の GPIO 仕様を照合してください（上記 Raspberry Pi ドキュメントの GPIO 節）。

---

## Linux / カーネル（I²C・SPI デバイス）

ラズパイ上では `/dev/i2c-*` や SPI がユーザーランドから利用されます。

| 説明 | URL |
|------|-----|
| Linux Kernel — I2C（概要） | https://www.kernel.org/doc/html/latest/i2c/index.html |
| Linux Kernel — SPI（概要） | https://www.kernel.org/doc/html/latest/spi/index.html |

---

## この索引の保守

- 新しいセンサーやディスプレイを追加したら、**製品ページ・データシート・Wiki** を本ファイルに追記する。
- `hardware_spec.md` のピンやバス番号と矛盾した場合は、**仕様書側を正として**索引の説明を直す。

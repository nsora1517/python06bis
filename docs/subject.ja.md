# Code Nexus

**抽象アーキテクチャ — データストリームからバトル戦略へ**

> **概要:** 抽象基底クラス、メソッドオーバーライド、サブタイプ・ポリモーフィズムを習得し、
> それらをシニアアーキテクトが実際に使うパターン — 構造的型付け、抽象ファクトリ、
> 交換可能なストラテジ — を通して実践する。

**Version: 1.0**

---

## 目次

| 章 | タイトル |
|---|---|
| I | [はじめに](#i-はじめに) |
| II | [AI に関する指示](#ii-ai-に関する指示) |
| III | [全体の指示](#iii-全体の指示) |
| IV | [演習 0: Data Processor](#iv-演習-0-data-processor) |
| V | [演習 1: データストリームのポリモーフィック処理](#v-演習-1-データストリームのポリモーフィック処理) |
| VI | [演習 2: Data Pipeline](#vi-演習-2-data-pipeline) |
| VII | [演習 3: エンティティファクトリとケイパビリティ](#vii-演習-3-エンティティファクトリとケイパビリティ) |
| VIII | [演習 4: 抽象ストラテジ](#viii-演習-4-抽象ストラテジ) |
| IX | [提出について](#ix-提出について) |

---

## I. はじめに

Code Nexus へようこそ、ストリームエンジニア!

時は 2087 年。広大なデジタル都市ネオ東京では、データが量子ファイバーネットワークを通じて、
ネオンのように光り輝く純粋な情報の河のように流れている。Code Nexus は人類最大の功績として
そこに立つ — 数十億のデータストリームが収束し、変換され、完璧な調和の中で進化していく
サイバネティックな大聖堂である。

しかし Nexus は単にデータを消費するだけではない。データを**理解する**。それぞれのデータ
ストリームは、独自のデジタル署名と独自の振る舞いのパターンを持っている。ひとつのシステムが、
どうやってこれほどの多様性を理解できるのだろうか?

**抽象クラス**、**ポリモーフィズム**、**メソッドオーバーライド**、**継承階層**の原則を
通じて、異なる種類のデータを同一のソフトウェアワークフローで扱えるようになる。

この理解は 2 つの楽章で築かれる。まずは基礎 — 抽象プロセッサ階層、任意のデータを処理できる
ものへ振り分けるストリーム、そして「正しく振る舞う」だけでどんなエクスポータでも受け入れる
プラグインシステム。

次にアーキテクチャ。Nexus の深部では戦闘サンドボックスが稼働しており、合成エンティティ同士を
戦わせてエンジンに負荷をかけている。これらのエンティティもまた単なるクラス階層にすぎないが、
基礎だけでは答えられない問いを教えてくれる — **誰がオブジェクトを生成してよいのか**、
**ある型のファミリーツリーを壊さずに追加能力を後付けするにはどうするのか**、そして
**呼び出し側に一切知らせずに実行時にアルゴリズムを差し替えるにはどうするのか**。

未来へようこそ。Code Nexus へようこそ。

---

## II. AI に関する指示

### 背景

学習の過程において、AI は多くの異なるタスクを支援できる。AI ツールの様々な能力と、それが
自分の作業をどう支えられるかを探る時間をとること。ただし、常に慎重に扱い、結果を批判的に
評価すること。コード、ドキュメント、アイデア、技術的な説明のいずれであっても、自分の質問が
うまく組み立てられていたか、生成された内容が正確かを完全に確信することはできない。仲間
(ピア) は、間違いや盲点を避けるための貴重なリソースである。

### 主要メッセージ

- 繰り返しの多い作業や退屈な作業を減らすために AI を使う。
- コーディング・非コーディングの両面でプロンプティングスキルを磨く — 将来のキャリアに役立つ。
- AI システムの仕組みを学び、よくあるリスク、バイアス、倫理的問題を予見し回避する。
- ピアと協働しながら、技術スキルとパワースキルの両方を築き続ける。
- 完全に理解し、責任を持てる AI 生成コンテンツのみを使用する。

### 学習者のルール

- AI ツールを探求しその仕組みを理解する時間をとり、倫理的に使用し潜在的なバイアスを
  減らせるようにすべきである。
- プロンプトを書く前に自分の問題について考えるべきである — これにより、正確な語彙を使った
  より明確で詳細かつ適切なプロンプトが書けるようになる。
- AI が生成したものは何であれ、体系的に確認・レビュー・疑問視・テストする習慣をつけるべきである。
- 常にピアレビューを求めるべきである — 自分自身の検証だけに頼ってはならない。

### フェーズの成果

- 汎用的かつドメイン特化のプロンプティングスキルを身につける。
- AI ツールを効果的に使い生産性を高める。
- 計算的思考、問題解決、適応力、協働力を引き続き強化する。

### コメントと例

- 試験や評価など、本当の理解を示さなければならない場面に定期的に遭遇する。準備を整え、
  技術スキルと対人スキルの両方を築き続けること。
- 自分の推論を説明し、ピアと議論することで、理解のギャップが明らかになることが多い。
  ピアラーニングを優先すること。
- AI ツールはあなた固有のコンテキストを欠いていることが多く、一般的な回答を返しがちである。
  同じ環境を共有するピアは、より適切で正確な洞察を提供できる。
- AI が「最もありそうな答え」を生成する傾向にある一方、ピアは代替的な視点や価値ある
  ニュアンスを提供できる。品質のチェックポイントとして彼らを頼ること。

> ✅ **よい実践**
>
> AI に「ソート関数をどうテストすればいい?」と尋ねる。いくつかアイデアをくれる。実際に
> 試し、結果をピアとレビューする。一緒にアプローチを洗練させる。

> ❌ **悪い実践**
>
> AI に関数全体を書かせ、プロジェクトにコピペする。ピア評価で、それが何をしているのか、
> なぜそうなのかを説明できない。信頼を失い、プロジェクトに落ちる。

> ✅ **よい実践**
>
> パーサの設計を AI に手伝ってもらう。それからピアとロジックを一通り確認する。バグを
> 2 つ見つけ、一緒に書き直す — よりよく、よりきれいに、そして完全に理解された状態で。

> ❌ **悪い実践**
>
> プロジェクトの重要な部分のコードを Copilot に生成させる。コンパイルは通るが、それが
> パイプをどう扱っているのか説明できない。評価で正当化に失敗し、プロジェクトに落ちる。

---

## III. 全体の指示

- プロジェクトは **Python 3.10 以降**で書かれていなければならない。
- プロジェクトは **flake8** のコーディング規約に準拠していなければならない。
- すべてのコードに**網羅的な型アノテーション**を含めなければならない。**mypy** で確認すること。
- 例外処理によってデータストリームを破損から保護すべきである。
- **許可された import: `abc` と `typing`**。外部ライブラリは禁止。
- すべての標準クラス・コレクションとそのメソッドは許可されている (int, str, list, dict など)。
- すべての組み込み関数は許可されている。ただし **`eval()` と `exec()` を除く**。

> ⚠️ **前提条件:** 演習 3 と 4 はパッケージとして構成され、互いを import する。
> `__init__.py` や「パッケージが何を公開するか」について不安があるなら、本課題の前に
> packaging のプロジェクトを終わらせること。

演習 0 〜 2 はリポジトリのルートに置く単一ファイルで、それぞれが前の演習を改良したものになる。
演習 3 と 4 はパッケージであり、**それぞれに `__init__.py` ファイルが必須**である。
テスト用スクリプトはすべてリポジトリのルートに置く。

プロジェクト終了時点で、ツリーは次のようになっているべきである:

```
.
|-- data_processor.py
|-- data_stream.py
|-- data_pipeline.py
|-- ex3
|   |-- __init__.py
|   `-- (演習に必要なすべてのファイル)
|-- battle.py
|-- capacitor.py
|-- ex4
|   |-- __init__.py
|   `-- (演習に必要なすべてのファイル)
`-- tournament.py
```

---

## IV. 演習 0: Data Processor

> **演習 0 — data_processor**
> **提出ファイル:** `data_processor.py`
> **許可:** 組み込み、標準型、`import typing`、`import abc`

**エンジニアリング・ブリーフィング:** Code Nexus へようこそ! われわれのデータ処理システムの
基礎を構築せよ。基底プロセッサのアーキテクチャを作成し、異なるデータ型が、それぞれ固有の
特性を保ちながら共通の処理インターフェースを共有できることを実証する。

この演習では **ABC (Abstract Base Class)** を使った抽象クラスの使用が必須である。まずは
共通のインターフェースを共有する別々のクラスを作る。次の演習で、それらを同一のワークフローに
統合する。

以下のアーキテクチャを構築する:

- `ABC` を継承し、共通の処理インターフェースを定義する抽象クラス `DataProcessor`。
- `DataProcessor` クラスを継承し、異なる種類のデータを処理する 3 つの特化クラス
  `NumericProcessor`、`TextProcessor`、`LogProcessor`。
- `DataProcessor` 内の 2 つの抽象メソッド: 入力データが現在のデータプロセッサにとって
  適切かを確認する `validate`、および入力データを処理する `ingest`。各特化クラスは
  これらのメソッドをオーバーライドする必要がある。
- `DataProcessor` 内の 1 つの通常メソッド: 取り込んだデータを出力する `output`。

以下の制約に従わなければならない:

- `validate` メソッドは `DataProcessor` クラス内で
  `validate(self, data: Any) -> bool` として定義する。特化クラス側のオーバーライド
  メソッドも**同じシグネチャを共有する** — どんなデータが送られてくるか知ることができず、
  任意の型を受け入れなければならないからである。このメソッドは、与えられたデータがこの
  データプロセッサで取り込めるかを示す `bool` を返す。
- `ingest` メソッドは `DataProcessor` クラス内で
  `ingest(self, data: Any) -> None` として定義する。特化クラス側のオーバーライド
  メソッドは、**期待する型に合わせた独自のシグネチャ**を持つ。ユーザーが `ingest` の
  呼び出し前に検証を行わず、不正なデータを渡した場合は、**例外を送出しなければならない**。
- `output` メソッドは `DataProcessor` クラス内で
  `output(self) -> tuple[int, str]` として定義する。特化クラスでオーバーライドする
  必要はない。
- `NumericProcessor` は `int`、`float`、およびその両方のリスト (型が混在したリストも
  含む) を取り込む。その後データを文字列に変換し、内部に (各要素を分離した状態で) 格納し、
  `output` メソッドで 1 つずつ取り出されるのを待つ。オーバーライドした `ingest` の
  シグネチャは、受け付ける型を反映していなければならない。
- `TextProcessor` は `str` と文字列のリストを取り込む。データを内部に (各要素を分離した
  状態で) 格納し、`output` メソッドで 1 つずつ取り出されるのを待つ。オーバーライドした
  `ingest` のシグネチャは、受け付ける型を反映していなければならない。
- `LogProcessor` は文字列のキー・値ペアからなる `dict`、およびその型のリストを取り込む。
  その後データを文字列に変換し、内部に (各要素を分離した状態で) 格納し、`output`
  メソッドで 1 つずつ取り出されるのを待つ。オーバーライドした `ingest` のシグネチャは、
  受け付ける型を反映していなければならない。
- `output` メソッドは、データプロセッサ内部に格納された**最も古いデータ片**を、そのデータ
  プロセッサ内での処理ランクとともに取り出す。取り出されたデータ片はデータプロセッサから
  削除される。

最後に、アーキテクチャをテストする:

- 各特化クラスのインスタンスを作成する。
- 各クラスについて、`validate` メソッドを通して有効なデータと無効なデータをテストする。
- 事前の検証なしで `ingest` メソッドに少なくとも 1 つの無効なデータを渡し、例外が
  送出されることを確認する。これにより mypy の警告が出るが、**意図的なもの**である。
- 各データプロセッサに様々なデータを取り込ませ、その後 `output` で取り出す。

**例:**

```console
$> python3 data_processor.py
=== Code Nexus - Data Processor ===

Testing Numeric Processor...
 Trying to validate input '42': True
 Trying to validate input 'Hello': False
 Test invalid ingestion of string 'foo' without prior validation:
 Got exception: Improper numeric data
 Processing data: [1, 2, 3, 4, 5]
 Extracting 3 values...
 Numeric value 0: 1
 Numeric value 1: 2
 Numeric value 2: 3

Testing Text Processor...
 Trying to validate input '42': False
 Processing data: ['Hello', 'Nexus', 'World']
 Extracting 1 value...
 Text value 0: Hello

Testing Log Processor...
 Trying to validate input 'Hello': False
 Processing data: [{'log_level': 'NOTICE', 'log_message': 'Connection to server'}, {'log_level': 'ERROR', 'log_message': 'Unauthorized access!!'}]
 Extracting 2 values...
 Log entry 0: NOTICE: Connection to server
 Log entry 1: ERROR: Unauthorized access!!
```

---

## V. 演習 1: データストリームのポリモーフィック処理

> **演習 1 — data_stream**
> **提出ファイル:** `data_stream.py`
> **許可:** 組み込み、標準型、`import typing`、`import abc`

**エンジニアリング・ブリーフィング:** 複数のデータ型を同時に扱える、適応的なストリーム処理
ワークフローを構築する時が来た。

演習 0 のコードを使い、改良する:

- 異なる型を含むデータのストリームを受け取り、ポリモーフィックな振る舞いを用いて各要素を
  適切なデータプロセッサへ振り分ける `DataStream` クラスを作成する。
- このクラスは、データストリームを処理する新しいデータプロセッサを登録できる次のメソッドを
  実装する:
  ```python
  def register_processor(self, proc: DataProcessor) -> None:
  ```
- このクラスは、パラメータとして受け取ったリストの各要素を解析し、適切な登録済みデータ
  プロセッサへ送る次のメソッドを実装する。どのデータプロセッサもある要素を扱えない場合は、
  エラーメッセージが表示される:
  ```python
  def process_stream(self, stream: list[typing.Any]) -> None:
  ```
- 最後に、ストリームの統計を表示する次のメソッドを実装する:
  ```python
  def print_processors_stats(self) -> None:
  ```
- データストリームが正しく処理されることを実証するテストシナリオを作成する。登録済みデータ
  プロセッサの統計を表示し、各データプロセッサの `output` メソッドで要素を消費し、更新された
  統計を表示する。

**例:**

```console
$> python3 data_stream.py
=== Code Nexus - Data Stream ===

Initialize Data Stream...
== DataStream statistics ==
No processor found, no data

Registering Numeric Processor

Send first batch of data on stream: ['Hello world', [3.14, -1, 2.71], [{'log_level': 'WARNING', 'log_message': 'Telnet access! Use ssh instead'}, {'log_level': 'INFO', 'log_message': 'User wil is connected'}], 42, ['Hi', 'five']]
DataStream error - Can't process element in stream: Hello world
DataStream error - Can't process element in stream: [{'log_level': 'WARNING', 'log_message': 'Telnet access! Use ssh instead'}, {'log_level': 'INFO', 'log_message': 'User wil is connected'}]
DataStream error - Can't process element in stream: ['Hi', 'five']
== DataStream statistics ==
Numeric Processor: total 4 items processed, remaining 4 on processor

Registering other data processors
Send the same batch again
== DataStream statistics ==
Numeric Processor: total 8 items processed, remaining 8 on processor
Text Processor: total 3 items processed, remaining 3 on processor
Log Processor: total 2 items processed, remaining 2 on processor

Consume some elements from the data processors: Numeric 3, Text 2, Log 1
== DataStream statistics ==
Numeric Processor: total 8 items processed, remaining 5 on processor
Text Processor: total 3 items processed, remaining 1 on processor
Log Processor: total 2 items processed, remaining 1 on processor
```

> 💡 **考察:** ポリモーフィズムはどのようにして、`DataStream` が具体的な実装を知らないまま
> ストリーム内の異なるデータ型を扱えるようにしているのか? この設計アプローチの利点は何か?

---

## VI. 演習 2: Data Pipeline

> **演習 2 — data_pipeline**
> **提出ファイル:** `data_pipeline.py`
> **許可:** 組み込み、標準型、`import typing`、`import abc`

**エンジニアリング・ブリーフィング:** 基礎編の最後の課題は、すべてを完全なデータ処理
パイプラインに統合し、エンタープライズ規模でのポリモーフィック・アーキテクチャの習熟を
実証することである。

演習 1 のコードを使い、完全なデータパイプラインが得られるように改良する。`DataStream`
クラスはすでに入力ストリームを正しく扱えている。次はパイプラインの**出力側**を扱う必要が
ある。これは、ダックタイピングによってエクスポート互換となるエクスポートクラスのプラグイン
システムによって実現する。

以下を実装する:

- 特別な `Protocol` クラスを継承する新しい `ExportPlugin` クラス。
- このクラスは、各エクスポートプラグインに対する制約として働く次のメソッドを定義する:
  ```python
  def process_output(self, data: list[tuple[int, str]]) -> None:
  ```
  `data` パラメータの型は、`DataProcessor` クラスの `output` メソッドの戻り値に対応する
  タプルのリストである。
- `DataStream` クラスは、`process_stream` の呼び出し後に使用される次のメソッドを実装する。
  これは登録済みの全データプロセッサから `nb` 個の要素を消費し、与えられた互換プラグインを
  使ってエクスポートする:
  ```python
  def output_pipeline(self, nb: int, plugin: ExportPlugin) -> None:
  ```
- 少なくとも **CSV エクスポートプラグイン**と **JSON エクスポートプラグイン**を作成する。
  これらのプラグインに特定の import を使う必要はない。有効な CSV 文字列と JSON 文字列を
  手動で作成する。

**例:**

```console
$> python3 data_pipeline.py
=== Code Nexus - Data Pipeline ===

Initialize Data Stream...

== DataStream statistics ==
No processor found, no data

Registering Processors

Send first batch of data on stream: ['Hello world', [3.14, -1, 2.71], [{'log_level': 'WARNING', 'log_message': 'Telnet access! Use ssh instead'}, {'log_level': 'INFO', 'log_message': 'User wil is connected'}], 42, ['Hi', 'five']]

== DataStream statistics ==
Numeric Processor: total 4 items processed, remaining 4 on processor
Text Processor: total 3 items processed, remaining 3 on processor
Log Processor: total 2 items processed, remaining 2 on processor

Send 3 processed data from each processor to a CSV plugin:
CSV Output:
3.14,-1,2.71
CSV Output:
Hello world,Hi,five
CSV Output:
WARNING: Telnet access! Use ssh instead,INFO: User wil is connected

== DataStream statistics ==
Numeric Processor: total 4 items processed, remaining 1 on processor
Text Processor: total 3 items processed, remaining 0 on processor
Log Processor: total 2 items processed, remaining 0 on processor

Send another batch of data: [21, ['I love AI', 'LLMs are wonderful', 'Stay healthy'], [{'log_level': 'ERROR', 'log_message': '500 server crash'}, {'log_level': 'NOTICE', 'log_message': 'Certificate expires in 10 days'}], [32, 42, 64, 84, 128, 168], 'World hello']

== DataStream statistics ==
Numeric Processor: total 11 items processed, remaining 8 on processor
Text Processor: total 7 items processed, remaining 4 on processor
Log Processor: total 4 items processed, remaining 2 on processor

Send 5 processed data from each processor to a JSON plugin:
JSON Output:
{"item_3": "42", "item_4": "21", "item_5": "32", "item_6": "42", "item_7": "64"}
JSON Output:
{"item_3": "I love AI", "item_4": "LLMs are wonderful", "item_5": "Stay healthy", "item_6": "World hello"}
JSON Output:
{"item_2": "ERROR: 500 server crash", "item_3": "NOTICE: Certificate expires in 10 days"}

== DataStream statistics ==
Numeric Processor: total 11 items processed, remaining 3 on processor
Text Processor: total 7 items processed, remaining 0 on processor
Log Processor: total 4 items processed, remaining 0 on processor
```

> 💡 **考察:** `DataProcessor` は ABC で、`ExportPlugin` は Protocol である。どちらも
> 「クラスが何を提供しなければならないか」を制約する。実際の違いは何か、そしてプラグイン
> システムはなぜ後者を望むのか?

---

## VII. 演習 3: エンティティファクトリとケイパビリティ

> **演習 3 — ex3**
> **提出ファイル:** `battle.py`、`capacitor.py`、必要なすべてのファイルを含むパッケージ
> としての `ex3/`
> **許可:** 組み込み、標準型、`import typing`、`import abc`

**エンジニアリング・ブリーフィング:** ここからはデータプレーンを離れ、Nexus の戦闘
サンドボックスへ移る。そこでは合成エンティティ同士を戦わせ、エンジンに負荷をかけている。

抽象階層の書き方はすでに知っている — 演習 0 で構築した。この演習は、その階層が残した
2 つの問いに答える。第一に、**誰がオブジェクトを生成するのか**: エンティティはファミリー
単位で存在し、進化し、呼び出し側のコードはどの具体クラスを受け取っているのか知る必要が
あってはならない (**抽象ファクトリパターン**)。第二に、**その能力が世界のすべての
エンティティに属するかのように装わずに、ある型に能力を与えるにはどうするか**
(**独立した抽象クラスとして保持されるケイパビリティ**)。

`ex3/` パッケージ内に、以下を実装する:

- エンティティの名前と種類 (type) の属性を持ち、抽象メソッド `attack` と、名前と種類から
  組み立てた標準メッセージを返す具象メソッド `describe` を持つ抽象クラス `Creature`
  (`ABC` を継承)。
- `Creature` を継承する 2 つの単純な具体エンティティ: `Flameling` と `Pyrodon`
  (それぞれの `attack` は適切なメッセージを返す。例を参照)。
- `transform` と `revert` の抽象メソッドを定義する抽象クラス `TransformCapability`
  (`ABC` を継承)。これは **`Creature` を継承してはならない** — 能力がすべての
  エンティティに強制されるべきではないからである。変換済みの状態を保持する属性があり、
  それが `attack` の返す内容を変える。
- `Creature` と `TransformCapability` の**両方**を継承する 2 つの具体エンティティ:
  `Shiftling` と `Morphagon`。
- `create_base` と `create_evolved` の抽象メソッドを持つ抽象クラス `CreatureFactory`
  (`ABC` を継承)。
- `CreatureFactory` を継承する 2 つの具体ファクトリ: `FlameFactory` (base は
  `Flameling`、evolved は `Pyrodon`) と `TransformCreatureFactory` (base は
  `Shiftling`、evolved は `Morphagon`)。
- `ex3` パッケージは**ファクトリのみを公開**しなければならず、具体エンティティを公開しては
  ならない。

> ℹ️ デザインパターン (抽象ファクトリ、および `Creature` を継承しないケイパビリティ) が
> 正しく実装されていれば、エンティティ名やファクトリ名は別のものを使ってもよい。

`battle.py` (リポジトリのルート) はファクトリのインターフェースをテストする:

- 両方のファクトリをインスタンス化する。
- ファクトリを受け取り、base エンティティを、次に evolved エンティティを生成し、それぞれに
  ついて describe と attack を行う単一の関数。
- 2 つのファクトリを受け取り、それらの base エンティティ同士を戦わせるもうひとつの関数。

**例:**

```console
$> python3 battle.py
Testing factory
Flameling is a Fire type Creature
Flameling uses Ember!
Pyrodon is a Fire/Flying type Creature
Pyrodon uses Flamethrower!

Testing factory
Shiftling is a Normal type Creature
Shiftling attacks normally.
Morphagon is a Normal/Dragon type Creature
Morphagon attacks normally.

Testing battle
Flameling is a Fire type Creature
 vs.
Shiftling is a Normal type Creature
 fight!
Flameling uses Ember!
Shiftling attacks normally.
```

`capacitor.py` (ルート) は transform ケイパビリティを試す:

- transform ファクトリを作成し、次にその base と evolved のエンティティを作成する。
- それぞれについて: describe、attack、transform、再び attack、revert。

**例:**

```console
$> python3 capacitor.py
Testing Creature with transform capability
 base:
Shiftling is a Normal type Creature
Shiftling attacks normally.
Shiftling shifts into a sharper form!
Shiftling performs a boosted strike!
Shiftling returns to normal.
 evolved:
Morphagon is a Normal/Dragon type Creature
Morphagon attacks normally.
Morphagon morphs into a dragonic battle form!
Morphagon unleashes a devastating morph strike!
Morphagon stabilizes its form.
```

> 💡 **考察:** ケイパビリティは、意図的に `Creature` ではない抽象クラスである。もし
> `transform` と `revert` を `Creature` 基底クラスに置いていたら、何が壊れる、あるいは
> 不可能になるだろうか?

---

## VIII. 演習 4: 抽象ストラテジ

> **演習 4 — ex4**
> **提出ファイル:** `tournament.py`、必要なすべてのファイルを含むパッケージとしての `ex4/`
> **許可:** 組み込み、標準型、`import typing`、`import abc`

前の演習で見たように、ケイパビリティを持つエンティティは異なる振る舞いをする: 変身する
エンティティは transform し、attack し、そして revert するが、単純なエンティティはただ
attack するだけである。異なるファミリーからエンティティを引き出してトーナメントで戦わせる
日が来たら、各ケイパビリティを把握したバトルコードが必要になるだろう。— あるいは、そうでは
ないかもしれない? **抽象ストラテジパターン**を使おう。

`ex4/` パッケージ内に、以下を実装する:

- `act` と `is_valid` の抽象メソッドを定義する抽象クラス `BattleStrategy`
  (`ABC` を継承)。`is_valid` は、そのエンティティがこのストラテジに適しているかを示す
  `bool` を返す。`act` はトーナメントから呼び出される。
- `BattleStrategy` を継承する 2 つの具体ストラテジ:
  - `NormalStrategy` — 任意のエンティティに適し、単に `attack` を呼ぶ。
  - `AggressiveStrategy` — transform ケイパビリティを持つエンティティに適し、
    transform、attack、そして revert を行う。
- ストラテジが有効でないエンティティに対して `act` が呼ばれた場合は、明確なメッセージを
  持つ**専用の例外を送出**する。

> ℹ️ ストラテジはケイパビリティを `isinstance` で確認し、具体的なファミリーは決して確認
> しない。単純なストラテジ 1 つとケイパビリティ対応のストラテジ 1 つが存在していれば、
> ストラテジを追加してもよい。

続いて `tournament.py` スクリプト (ルート) は:

- `ex3` からエンティティファクトリを、そしてストラテジを作成する。
- 対戦相手のリスト (各要素は `CreatureFactory` と `BattleStrategy` のタプル) を受け取り、
  各対戦相手が他のすべてと 1 度ずつ対戦し、各エンティティのストラテジを適用し、無効な
  エンティティ・ストラテジの組み合わせでは中断する、**単一のバトル関数**を定義する。

**例:**

```console
$> python3 tournament.py
Tournament 0 (basic)
 [ (Flameling+Normal), (Shiftling+Aggressive) ]
*** Tournament ***
2 opponents involved

* Battle *
Flameling is a Fire type Creature
 vs.
Shiftling is a Normal type Creature
 now fight!
Flameling uses Ember!
Shiftling shifts into a sharper form!
Shiftling performs a boosted strike!
Shiftling returns to normal.

Tournament 1 (error)
 [ (Shiftling+Aggressive), (Flameling+Aggressive) ]
*** Tournament ***
2 opponents involved

* Battle *
Shiftling is a Normal type Creature
 vs.
Flameling is a Fire type Creature
 now fight!
Shiftling shifts into a sharper form!
Shiftling performs a boosted strike!
Shiftling returns to normal.
Battle error, aborting tournament: Invalid Creature 'Flameling' for this aggressive strategy
```

> 💡 **考察:** トーナメントのコードは、エンティティがどのファミリーに属するかを一切
> 確認していないにもかかわらず、それぞれが異なる戦い方をする。その判断はどこへ移ったのか、
> そして新しいケイパビリティが追加された日に、それは何をもたらすのか?

---

## IX. 提出について

いつもどおり、課題は自分の Git リポジトリに提出する。ディフェンス (評価) で評価されるのは
リポジトリ内の作業のみである。ファイル名が正しいか、念入りに再確認することを惜しまないこと。

> ⚠️ 評価の際には、ポリモーフィックな振る舞いの説明、メソッドオーバーライドの実演、
> 新しいデータ型・新しいエンティティファミリー・新しいストラテジによるシステムの拡張、
> あるいは処理の振る舞いの変更を求められることがある。継承がどのようにコードの再利用を
> 可能にしつつ振る舞いの特化を許すのか、そして各デザインパターン (抽象ファクトリ、
> ケイパビリティ、抽象ストラテジ) がそもそも**なぜ**存在するのかを、必ず理解しておくこと。

> ℹ️ 提出が必要なのは、本プロジェクトの subject が要求しているファイルのみである。

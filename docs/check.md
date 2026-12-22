# Ex0 / Ex1 / Ex2 振り返り — 大事だったこと / 学んでほしかったこと / 学んだこと

技術的な「どう動くか」は [memo.md](memo.md) に。こちらは「何を学ぶ課題だったか」の整理。

---

## 1. subject が学ばせようとしていたこと

サブタイトルが `Abstract Architecture, from Data Streams to Battle Strategies`、
Summary が「抽象基底クラス、メソッドオーバーライド、サブタイプ・ポリモーフィズムを習得し、
それらをシニアアーキテクトが実際に使うパターンを通して実践する」。

課題全体は2部構成になっている。

| | 内容 | 学ぶこと |
|---|---|---|
| Ex0 | 抽象プロセッサ階層 | **基礎** — ABC、オーバーライド、継承による再利用 |
| Ex1 | データストリームの振り分け | ポリモーフィズムの**実用** |
| Ex2 | エクスポートプラグイン | `Protocol`(構造的型付け)と ABC の違い |
| Ex3 | 抽象ファクトリ + ケイパビリティ | 誰がオブジェクトを作るか、能力の後付け |
| Ex4 | 抽象ストラテジ | 実行時のアルゴリズム差し替え |

Ex0 は「基礎」と書かれているが、実際には **Ex1〜Ex2 で必要になる構造を先に仕込ませる**設計になっていた。
`output` が `tuple[int, str]` を返す理由も、`validate` が `Any` を強制される理由も、
Ex0 の文面だけ読んでも分からない。Ex1・Ex2 の期待出力と突き合わせて初めて意図が見える。

### Ex0 に仕込まれていたもの

- **`output` の `int`** … Ex2 の `{"item_3": "42", ...}` と一致させるための通し番号。
  「残りキューの位置」と誤解すると Ex1・Ex2 で作り直しになる
- **`validate` の `Any`** … Ex1 の `DataStream` が型を知らずに全プロセッサへ問い合わせるため
- **`total` / `remaining`** … Ex1 の統計表示。`_counter` と `len(_queue)` でそのまま取れる形にしておく必要があった

---

## 2. 大事だった判断(評価の核心)

### どこに何を置くか
subject は「`output` は特化クラスでオーバーライド不要」としか書いていない。
ここから「`output` が読むデータ構造は基底が持つしかない」が導かれ、
結果として「特化クラスは**判定基準**と**変換方法**だけを持つ」という層の分け方が決まる。

> 仕様の一文から構造が一意に決まる。これが設計を「考える」ということ。

### 契約の非対称性
同じ抽象クラスの中で、`validate` は同一シグネチャを強制され、`ingest` は型を狭めることを要求される。
一見ちぐはぐだが、呼ばれる順番を考えると筋が通る。

```
validate … 型が分からない段階で呼ばれる入口  → Any でなければならない
ingest   … 検証を通った後に呼ばれる         → 型を宣言できる
```

Liskov 置換原則(引数は反変・戻り値は共変)に照らすと `ingest` の絞り込みは違反だが、
基底が `Any` なので型チェッカが検査を降り、エラーにならない。
**`Any` は柔軟性と引き換えに型安全を手放す**、という取引がここに現れている。

### 重複をどこまで消すか
3クラスの `validate` / `ingest` は形がほぼ同じ。これは減らせない(subject が各クラスでの
オーバーライドを要求している)。代わりに共通部分(`_store` の採番、`output` の取り出し)は
基底に上げた。「消せる重複」と「仕様上の重複」を区別できることが大事。

---

## 3. 実際に学んだこと

### 設計を先に固めると後が楽
Ex2 の期待出力を Ex0 の時点で照合したので、通し番号の仕様を一発で正しく実装できた。
照合結果は完全一致だった:

```
batch2 後: total 11 / remaining 8      ← subject 期待 total 11 / remaining 8
5個消費 : {"item_3": "42", "item_4": "21", "item_5": "32", "item_6": "42", "item_7": "64"}
subject : {"item_3": "42", "item_4": "21", "item_5": "32", "item_6": "42", "item_7": "64"}
```

**先の課題の期待出力を読んでから設計する**のは有効な戦略。

### ヘルパに切り出す効果
`_is_numeric` を独立させたことで、`validate([True])` のような入れ子のケースも自動的に
一貫した判定になった。判定基準が1箇所にあるので、ずれようがない。

同じく `_store` を基底に置いたことで、3クラスの採番が構造的にずれなくなった。

### mypy と実行テストは補完関係
片方だけでは捕まらないバグを両方経験した。

| バグ | mypy | 実行 |
|---|---|---|
| `self._is_numeric` のコピペ残り | **検出** (`attr-defined`) | — |
| `isinstance(value, (value, str))` | 見逃し(`Any` のため) | **TypeError** |
| `validate` の `return` 漏れ | **検出** (`Missing return statement`) | 静かに `None` を返すだけ |
| `append(a, b)` の引数2個 | **検出** (`call-arg`) | TypeError |
| `output(data)` の余計な引数 | 見逃し | **TypeError** |
| `ingest` の呼び忘れ | 見逃し | **NoDataError** |

`Any` を書いた場所は mypy が黙るので、実際に動かすしかない。
逆に `return` 漏れのような「静かに壊れる」ものは実行では気づきにくく、mypy が要る。

### 型エラーが設計の証拠になる
最後に残った mypy エラー1件は、消すべきものではなく**残すべきもの**だった。
「シグネチャを狭めたから静的に警告できる。それでも実行時に渡されたら例外で止める」
という二重防御の証明になっている。

### Python の言語仕様で詰まった点
詳細は memo.md の「踏んだ罠」に。特に効いたのは:

- **`bool` は `int` のサブクラス** … 型階層を知らないと `True` が数値として通る
- **比較演算子では型を調べられない** … `42 == int` は必ず False。`isinstance` を呼ぶ
- **ジェネリクスは実行時に消える** … `isinstance(d, dict)` は中身を見ない。
  逆に `isinstance(d, dict[str, str])` は TypeError
- **`list` は invariant** … 可変だから。`list[int]` は `list[int|float]` として渡せない
- **ジェネレータ式と for 文の使い分け** … 「まとめて1回渡す」か「1個ずつ何度も呼ぶ」か

### 作業環境も実力のうち
ホームディレクトリが inode 不足(残り2342)でファイルが0バイトになり、作業を失いかけた。
復旧できたのは VS Code のローカル履歴が残っていたため。

- **こまめにコミットする**(git があれば最初から問題にならなかった)
- `.gitignore` でキャッシュを除外する(`__pycache__` が追跡されていた)
- 42 のホームは容量が小さい。古い課題の `a.out` や `.swp` がゴミ箱に溜まる

---

## 4. 評価で聞かれそうな質問

**Q. ポリモーフィズムはどこで効いているか**
同じ `validate(data)` という呼び方で、クラスごとに答えが変わる。
`42` は numeric で True、text で False。この差そのものが Ex1 の振り分けロジックになる。
`DataStream` は型判定を一切せず、各プロセッサに「食えるか」を聞くだけ。

**Q. なぜ `validate` は `Any` なのか**
`DataStream` が型を知らないまま全プロセッサへ同じ呼び方で問い合わせる必要があるから。
基底と同一シグネチャでなければポリモーフィズムが成立しない。

**Q. 継承によるコード再利用はどこか**
`__init__`・`_store`・`output` は基底にあり、3クラスが共有している。
特化クラスは `validate` と `ingest` だけを持つ。
`TextProcessor`・`LogProcessor` を追加したとき、基底は一切変更不要だった。

**Q. 新しいデータ型を追加するには**(拡張を求められた場合)
`DataProcessor` を継承したクラスを1つ作り、`_is_xxx` / `validate` / `ingest` を書くだけ。
基底も既存の3クラスも触らない。`ingest` の最後で `self._store(文字列)` を呼べば採番は自動。

**Q. `bool` を弾いた理由**
`bool` は `int` のサブクラスなので `isinstance(True, int)` が True になる。
`True` を数値データとして扱うのは意味的に不適切と判断し、先に除外した。

**Q. 空リスト / 空 dict を受け付ける理由**
`all([])` は vacuous truth で True。ingest しても何も増えず実害がないため許容した。
弾く設計にするなら空判定を足す。

**Q. ABC と Protocol の違い**(Ex2 で必須)
ABC は**名前による**型付け(継承を宣言する必要がある)。
Protocol は**構造による**型付け(メソッドが合えばよい、継承不要)。
プラグインシステムは「後から誰でも足せる」ことが要件なので Protocol が向く。

---

## 5. Ex1 以降への引き継ぎ

Ex0 で用意済みで、そのまま使えるもの:

- `_counter` → Ex1 の統計 `total N items processed`
- `len(self._queue)` → Ex1 の統計 `remaining N on processor`
- `validate` のクラス別実装 → Ex1 の振り分けロジックそのもの
- `output()` が返す `tuple[int, str]` → Ex2 の `ExportPlugin.process_output` の引数型と一致

Ex1 で書くのは `DataStream` だけ。プロセッサ側は変更不要のはず。

```python
class DataStream:
    def register_processor(self, proc: DataProcessor) -> None: ...
    def process_stream(self, stream: list[typing.Any]) -> None: ...
    def print_processors_stats(self) -> None: ...
```

`process_stream` の骨格:

```
各要素 e について:
    登録済みプロセッサ p を順番に見る:
        if p.validate(e):
            p.ingest(e); 次の要素へ
    誰も True を返さなかった → "DataStream error - Can't process element in stream: ..."
```

Ex3 以降はパッケージ構成になるので、`__init__.py` と「パッケージが何を公開するか」の
理解が前提になる(subject に明記あり)。

---

# Ex1 振り返り

## 6. Ex1 の狙い

Ex0 で作った3つのプロセッサを、**1つのワークフローに統合**する演習。
新しく書くのは `DataStream` クラスだけで、**Ex0 のプロセッサは1行も変更しなかった**。
これ自体が Ex0 の設計が正しかったことの証明になっている。

実際、着手前に subject の期待値を検算したところ、Ex0 のクラスのまま3段階すべて一致した:

```
1巡目(Numeric のみ)  total 4, remaining 4     期待 4/4   ✓
2巡目(3つとも)       8/8, 3/3, 2/2            期待 同じ  ✓
消費後               8/5, 3/1, 2/1            期待 同じ  ✓
```

## 7. Ex1 で大事だった判断

### DataStream は何も継承しない
`DataProcessor` を継承してはいけない。is-a / has-a の区別:

```
NumericProcessor は DataProcessor である   → is-a  → 継承
DataStream は プロセッサを持っている        → has-a → コンポジション
```

`DataStream` は「データプロセッサの一種」ではなく、**集めて使う側**。立場が逆。
また実装が1つしかないので ABC にする理由もない(抽象化は複数実装を差し替えるための道具)。

ただし `DataProcessor` を**型注釈で名指しはする**:

```python
def register_processor(self, proc: DataProcessor) -> None:
```

継承する(自分がその一種になる)のと、型に使う(相手にその資格を要求する)のは別。
この型注釈があるから、中身が何であれ `validate` / `ingest` を持つと信頼できる。

### 統計アクセサをどこに置くか
`DataStream` が各プロセッサの `total` と `remaining` を必要とするが、
`_counter` / `_queue` はアンダースコア付き。選択肢は2つだった:

| 方法 | 評価 |
|---|---|
| `proc._counter` を直接読む | 他クラスから private を触る。評価で突かれやすい |
| `DataProcessor` にアクセサを足す | カプセル化が保たれる。**こちらを選んだ** |

subject が「演習0のコードを使い、改良する」と書いているので、基底にメソッドを足すのは想定内。
`name()` / `total_processed()` / `remaining()` を `output` や `_store` と同じ層に置いた。

**最初これを `DataStream` の中に書いてしまい、mypy が6件のエラーで教えてくれた:**

```
error: "DataStream" has no attribute "_name"
error: "DataStream" has no attribute "_counter"
error: "DataStream" has no attribute "_queue"
```

属性は定義したクラスのものであって、別クラスからは見えない。置き場所を間違えると即座に分かる。

### 登録という仕組みの意味
同じ batch を2回流して結果が変わることが、`register_processor` の存在価値を示している。

```
Numeric だけ登録        → 'Hello world' はエラー
Numeric + Text を登録   → Text が処理する
```

`__init__` で3つを直接生成してしまうと、`DataStream` が具体クラス名を知ることになり、
新しいプロセッサ型を足すたびに `DataStream` の書き換えが必要になる。
外から登録する形にすれば `DataStream` は永久に変更不要。

## 8. Ex1 で踏んだ罠

### メソッドにはレシーバが要る
```python
output()        # NameError: name 'output' is not defined
num.output()    # OK
```
`output` はグローバル関数ではなくメソッド。しかも**レシーバが「どのキューを触るか」を決めている**。
`num.output()` は `num._queue` から、`tex.output()` は `tex._queue` から取り出す。
ドットの前を省略すると、どのプロセッサか決まらない。

### `{}` は f-string の外では set / dict
```python
print({f()})         # {None}  ← セットができる
print(f"{f()}")      # None    ← f-string なら埋め込み
f"... {}"            # SyntaxError: f-string: empty expression not allowed
```
`{}` を空にして後から埋めるのは `.format()` の記法。f-string は波カッコに式が必要。

### `-> None` のメソッドは print で包まない
```python
st.print_processors_stats()          # 2行だけ          ✓
print(st.print_processors_stats())   # 2行 + None       ✗
```
中で print するメソッドは、呼ぶだけでよい。戻り値型が使い方のヒントになる。

```
-> None  → そのまま呼ぶ(中で何かする)
-> str   → print か f-string で表示する
```

### 隣接する文字列リテラルは空白なしで連結される
```python
print("DataStream error -"
      f"Can't process element in stream: {e}")
→ "DataStream error -Can't process..."     ← 継ぎ目にスペースが入らない
```
79文字制限で行を折ったときに起きる。**どちらかの断片の端にスペースを置く**(末尾が安全)。
目視では気づきにくいので `diff` で検出する。

### 変数の型は初回代入で確定する
```python
pro = NumericProcessor("Numeric Processor")
pro = TextProcessor("Text Processor")
→ error: Incompatible types in assignment
  (expression has type "TextProcessor", variable has type "NumericProcessor")
```
mypy は最初の代入で `pro: NumericProcessor` と推論する。別の型を入れられない。
そもそも後で個別に `output()` を呼ぶため、3つとも別変数にする必要があった。

### 型注釈は def 実行時に評価される
```python
class Stream:
    def register(self, proc: Processor) -> None:   # ← ここで Processor を解決しようとする
        pass
class Processor:
    pass
→ NameError: name 'Processor' is not defined
```
`DataStream` を `DataProcessor` より前に置くと起きる。**使われる側が上、使う側が下**。
メソッドの*中身*は呼ばれた時に解決されるので順序は関係ない。注釈だけが前倒しで評価される。

### 構文エラーは他の全チェックを封じる
```
E999 IndentationError → flake8 の他の指摘も mypy も全部止まる
```
書きかけでも構文だけは通る状態を保つ(`...` を置く)ほうが、作業効率が良い。

### 固定文字列をどこに書くかで是非が変わる
```
クラスのメソッドの中   → NG。どんな入力にも使える必要がある
テストシナリオの中     → OK。特定の値を実演するのが役目
```
`print_processors_stats` の中に `"Numeric Processor: total 4 items..."` と書いたのは**バグ**。
`batch = ['Hello world', ...]` や `"Numeric 3, Text 2, Log 1"` は**正しい**。
ただし同じ数字を2箇所(メッセージとループ回数)に独立して書くとズレるリスクがある。

## 9. Ex1 の考察課題への答え

> ポリモーフィズムはどのようにして、`DataStream` が具体的な実装を知らないまま
> ストリーム内の異なるデータ型を扱えるようにしているのか? この設計アプローチの利点は何か?

```python
def process_stream(self, stream: list[Any]) -> None:
    for e in stream:
        hit = next((p for p in self._processors if p.validate(e)), None)
        if hit is None:
            print(f"DataStream error - Can't process element in stream: {e}")
        else:
            hit.ingest(e)
```

`DataStream` に `isinstance` は1つも無い。「`validate` に聞く」だけで振り分けが成立している。
型を見分ける知識は各プロセッサ側にあり、`DataStream` は `DataProcessor` という**約束**しか知らない。

利点:
- **拡張性** … `ImageProcessor` を追加しても `DataStream` は1文字も変更不要
- **責任の局在** … 「何を受け付けるか」の判断が各プロセッサに閉じている
- **順序による優先度** … 登録順がそのまま優先順位になる(リストが順序を保つため)

## 10. Ex2 への引き継ぎ

Ex1 までで用意済みのもの:

- `output()` が返す `tuple[int, str]` → `ExportPlugin.process_output(data: list[tuple[int, str]])` の引数型と一致
- `DataStream` が全プロセッサを保持 → `output_pipeline(nb, plugin)` で全部から nb 個消費できる
- `print_processors_stats` → Ex2 の期待出力でもそのまま使われる

Ex2 で新しく学ぶのは **`Protocol`(構造的型付け)**:

```
ABC       名前による型付け。継承を宣言する必要がある
Protocol  構造による型付け。メソッドが合えばよい、継承不要
```

プラグインは「後から誰でも足せる」ことが要件なので Protocol が向く。
CSV と JSON のエクスポータを、特定の import なしで手書きする。

---

# Ex2 振り返り

## 11. Ex2 の狙い

パイプラインの**出力側**を、プラグインシステムとして作る演習。
Ex0・Ex1 のクラスは**一切変更せず**、追加だけで実現できた。

新しく学ぶのは `Protocol`(構造的型付け)。Ex0 の ABC と対になる概念。

```
ABC       名前による型付け。class X(Base) と継承を宣言する必要がある
Protocol  構造による型付け。メソッドの形が合えばよい、継承不要
```

`CsvExportPlugin` は `ExportPlugin` を**継承していない**のに `output_pipeline` に渡せる。
これが「ダックタイピングによってエクスポート互換となる」の実装。

### ダックタイピングとの関係

3つは別の概念:

| | 何を見るか | いつ判定するか |
|---|---|---|
| 名前的型付け(ABC) | 継承の宣言 | 静的 + 実行時 |
| 構造的型付け(Protocol) | メソッドの形 | **静的**(mypy) |
| ダックタイピング | 何も見ない。呼んでみる | **実行時**(失敗して初めて分かる) |

Protocol は**ダックタイピングを型チェッカで検査できるようにしたもの**。
実行時の振る舞いは同じ(継承不要)だが、間違いが実行前に分かる。

実装途中、`process_output` がまだ無い段階で mypy がこう言った:

```
error: Argument 2 to "output_pipeline" has incompatible type "CsvExportPlugin";
       expected "ExportPlugin"
```

`process_output` を書いた瞬間にこのエラーが消えた。継承は一度も書いていない。
**これが Protocol が機能している証拠**で、評価でそのまま見せられる。

## 12. Ex2 で大事だった判断

### 責任の分割
```
output_pipeline   取り出す係    各プロセッサから nb 個ずつ output()
process_output    形にする係    受け取ったリストを CSV / JSON の形で print
```

`DataStream` が直接 CSV を print していたら、JSON 対応のたびに `DataStream` を書き換えることになる。
`process_output` という約束を挟むことで、`DataStream` は「誰かに渡す」だけで済む。

Ex1 の入力側と同じ構造:

```
Ex1  入力側: どのプロセッサが処理するか  → validate に聞く
Ex2  出力側: どの形式で出力するか        → process_output に任せる
```

どちらも `DataStream` が具体的な実装を知らない。

### 同じ入力、違う使い方
```python
CSV   print(",".join(v for _, v in data))                              # rank を捨てる
JSON  print('{' + ", ".join(f'"item_{k}": "{v}"' for k, v in data) + '}')  # rank を使う
```

同じ `list[tuple[int, str]]` を受け取って、**使う部分が違う**のがプラグインの個性。

### `nb` 個「まで」
```
Numeric  残4 → nb=3 → 3個   残1
Log      残2 → nb=3 → 2個   残0   ← 足りない。エラーにしない
```

`range(nb)` が上限を決め、`break` が在庫切れを見る。両方あって「nb 個まで」になる。
`remaining()` で事前確認する方式を選んだ(例外は「想定外」に使うもの、という整理)。

### JSON のキーが Ex0 の設計を検証した
```
{"item_3": "42", "item_4": "21", ...}
```

CSV で rank 0〜2 を消費した後、JSON が `item_3` から始まる。
**番号が巻き戻っていない** = `_counter` と `len(_queue)` を分けた Ex0 の判断が正しかった。
もし `len(_queue)` から番号を計算していたら `item_0` から始まってしまう。

## 13. Ex2 で踏んだ罠

### `join` の向き
```python
data.join(",")      # AttributeError: 'list' object has no attribute 'join'
",".join(data)      # 正しい向き
```
`join` は**文字列**のメソッド。「区切り文字を使ってこれらを繋ぐ」という語順。
日本語の「リストをカンマで繋ぐ」とは主語が逆になる。

さらに `join` は文字列の集まりしか受け取らない:
```python
",".join(data)                   # TypeError: expected str instance, tuple found
",".join(v for _, v in data)     # 値を取り出してから渡す
```

### join は区切りを「間」にだけ入れる
```python
for d in data: print(d[1], end=''); print(',', end='')   # 3.14,-1,2.71,  ← 末尾に余る
",".join(d[1] for d in data)                             # 3.14,-1,2.71   ← 正しい
```
要素1個なら区切りなし、0個なら空文字列と、境界条件も正しく処理する。
手で `if` を書いて「最後だけカンマを付けない」ロジックを作る必要はない。

### print は引数の間にスペースを入れる
```python
print('{', body, '}')      # { "item_3": "42" }   ← スペースが入る
print('{' + body + '}')    # {"item_3": "42"}     ← 密着させたいなら連結
```

### f-string の入れ子は 3.10 では同じクォートを使えない
```python
f'{", ".join(f'"item_{k}": "{v}"' for k, v in data)}'
#            ^ ここで外側が終わったと解釈される
→ SyntaxError: f-string: unmatched '('
```
Python 3.12 以降は可能(PEP 701)だが、この環境は 3.10。

### 外側の f-string はそもそも不要
```python
', '.join([...])     # すでに文字列を返す
f'{上記}'            # 包んでも同じもの。意味がない
```
**f-string が中身1つの `{...}` だけでできている場合、それは何もしていない。**
外側を外せば入れ子が消え、クォートの衝突も起きない。
f-string が要るのは「変数を文字列に埋め込むとき」だけ。

### 裸の波カッコは set になる(Ex1 と同じ罠の再発)
```python
print('{' + {", ".join(...)} + '}')
#           ^              ^  f-string の外なので集合リテラル
→ TypeError: can only concatenate str (not "set") to str
```
`f'{...}'` を外すときは **f・クォート・波カッコの3つ**を消す。
波カッコだけ消し残すと、今度は集合として解釈される。

見分け方:
```
'{'      クォートの中  → 出力される文字。残す
{ ... }  クォートの外  → 集合リテラル。削除
```

### インデントが処理の意味そのもの
```
plugin.process_output(taken) の位置:
    外側ループの中(12桁)  → プロセッサごとに1回   ← 正しい
    外側ループの外( 8桁)  → 全体で1回だけ
    内側ループの中(16桁)  → 1個取るたびに1回
```
字下げを変えると「繰り返す範囲」が変わる。mypy は `Success` と言う
(Python はループ変数がループ後も残るので、構文としては正しい)。
**論理だけが違うケースは型チェッカでは捕まらない。**

### プラグインは引数を取らない
```python
CsvExportPlugin("Csv Export Plugin")   # TypeError: takes no arguments
CsvExportPlugin()                      # __init__ を定義していないので引数なし
```
`NumericProcessor("Numeric Processor")` のように名前を渡すのはプロセッサ側の仕様。

### 自分で作ったメソッドを使う
`main` の中で `process_output` を直接ループで呼ぼうとしたが、それは `output_pipeline` の仕事。
```python
st.output_pipeline(3, CsvExportPlugin())    # これ1行で済む
```
`main` の役目は「どのプラグインで何個出すか」を指示するだけ。

### テストシナリオは順序がすべて
統計を5回出す必要があり、`process_stream` と `print_processors_stats` の**順番**で数字が変わる。
```python
print_processors_stats(); process_stream(batch2)   # 流す前の数字が出る
process_stream(batch2); print_processors_stats()   # 正しい
```
新しい呼び出しを足したとき、**古い方を消し忘れて統計が2ブロック出た**ミスもした。
期待出力との diff が唯一の確実な検証手段。

### Ex1 と空行の位置が違う
```
Ex1:  Initialize Data Stream...
      == DataStream statistics ==      ← 直前に空行なし
Ex2:  Initialize Data Stream...
                                       ← 空行あり
      == DataStream statistics ==
```
前の演習からコピーすると全部ずれる。期待出力を毎回確認する。

## 14. Ex3 への引き継ぎ

Ex0〜Ex2(基礎編)完了。ここまでで扱った概念:

```
抽象基底クラス(ABC)     DataProcessor
メソッドオーバーライド     validate / ingest
サブタイプ・ポリモーフィズム  DataStream の振り分け
構造的型付け(Protocol)  ExportPlugin
コンポジション             DataStream がプロセッサを持つ
```

Ex3 以降は**パッケージ構成**になる(subject に明記)。
`__init__.py` と「パッケージが何を公開するか」の理解が前提。

Ex3 は抽象ファクトリ + ケイパビリティ:
- 誰がオブジェクトを作るか(ファクトリ)
- 能力をどう後付けするか(多重継承。`super()` が初めて必要になる)

`super()` を使う場面は memo.md の「継承したメソッドは self で呼ぶ」を参照。

# Ex0 振り返り — 大事だったこと / 学んでほしかったこと / 学んだこと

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

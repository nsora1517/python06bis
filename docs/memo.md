# Code Nexus Ex0 — 設計メモ

`data_processor.py` の構造・設計判断・踏んだ罠のまとめ。ピア評価の受け答え用。

---

## 1. 2層構造

メソッドがどちらのクラスに住んでいるか:

```
特化層  NumericProcessor / TextProcessor / LogProcessor
          validate      ... 何を受け付けるか
          ingest        ... どう文字列化するか
          _is_xxx       ... 1個の値が受け付け可能かの判定
          │
          │  _store() を呼んで降りる(一方向)
          ↓
基底層  DataProcessor (ABC)
          __init__      ... _name / _queue / _counter を用意
          _store        ... 採番してキューに積む
          output        ... 最古を取り出して削除
```

**特化クラスは `__init__` を書いていない。** 基底のものをそのまま継承している。

**処理は常に「特化 → 基底」の一方向に降りる。** 基底が特化を呼ぶことはない(抽象メソッド経由を除く)。
だから `TextProcessor`・`LogProcessor` を足しても基底は一切変更不要だった。

**状態を持つのは基底だけ。** 特化クラスは `self._queue` を直接触らず、`_store` を通してのみ書き込む。
だから3クラスで採番が絶対にずれない。

---

## 2. 処理順(`test_num()` の実トレース)

### 【1】インスタンス生成
```
→ __init__('Numeric Processor')          [基底]
    状態: _queue=[]  _counter=0
```

### 【2】validate(42) — 検証だけ、状態は変わらない
```
→ validate(42)                           [特化]
  → _is_numeric(42) ← True
  ← True
```

### 【3】ingest('foo') — 検証なしの不正データ
```
→ ingest('foo')                          [特化]
  → validate('foo')                      ← ingest が自分で validate を呼ぶ
    → _is_numeric('foo') ← False
  ✗ InvalidDataError: Improper numeric data
```

ポイント: `_store` に**到達する前に**例外で抜けるので、キューには何も入らない。
途中まで書き込んで壊れる状態が起きない = subject の「例外処理によってデータストリームを破損から保護する」。

### 【4】ingest([1, 2, 3]) — 正常データ
```
→ ingest([1, 2, 3])                      [特化]
  → validate([1, 2, 3])
    → _is_numeric([1, 2, 3]) ← False     第1分岐: リスト自体は単体の数値か? → 違う
    → _is_numeric(1) ← True              第2分岐: all() が要素ごとに呼ぶ
    → _is_numeric(2) ← True
    → _is_numeric(3) ← True
    ← True
  → _store('1')                          [基底]  _queue=[(0,'1')]                 _counter=1
  → _store('2')                          [基底]  _queue=[(0,'1'),(1,'2')]         _counter=2
  → _store('3')                          [基底]  _queue=[(0,'1'),(1,'2'),(2,'3')] _counter=3
```

`_is_numeric` が4回呼ばれる。1回目が `validate` の第1分岐、残り3回が第2分岐の `all()`。

### 【5】output() — 取り出し
```
→ output()                               [基底]
  ← (0, '1')
    _queue=[(1,'2'),(2,'3')]  _counter=3  ← カウンタは減らない
```

**特化クラスのコードを1行も通らない。**

---

## 3. `output()` が返すタプルの意味

```python
rank, value = numeric.output()
```

| | 意味 | いつ決まる | 消費すると |
|---|---|---|---|
| `rank` | そのプロセッサが**何個目に受け取ったデータか** | `ingest` の瞬間 | 変わらない。番号は進み続ける |
| `value` | 文字列化済みのデータ。**必ず `str`** | `ingest` の瞬間 | — |

`rank` は**キュー内の index ではない**。証拠:

```
ingest([10,20,30])  _queue=[(0,'10'), (1,'20'), (2,'30')]
output() → rank=0
取り出し後           _queue=[(1,'20'), (2,'30')]
output() → rank=1    ← 取り出したのはキューの0番目なのに rank は 1
```

`_store` で `(self._counter, string)` のタプルを作った時点で番号が焼き付く。
データが列の中で前に移動しても番号は動かない。

`output` に引数が無いのは、データが既にプロセッサ内部にあるから。
`ingest(data)` が入れて、`output()` が出す。

---

## 4. 設計判断(評価で聞かれる)

### なぜ状態が基底クラスにあるのか
subject が「`output` は特化クラスでオーバーライド不要」と指定している。
オーバーライド不要で基底のコードだけが動くなら、`output` が読むデータ構造も基底が持つしかない。
結果、3クラスは「何を受け付けるか」と「どう文字列化するか」だけが固有になった。

### なぜ `_counter` をキューと別に持つのか
番号は ingest 時に確定し、消費してもリセットされない。
`len(self._queue)` から計算すると、取り出した後に番号が巻き戻る。

Ex2 の期待出力と照合済み:
```
3個消費後の次の5個 → {"item_3": "42", "item_4": "21", "item_5": "32", "item_6": "42", "item_7": "64"}
subject の期待値    → {"item_3": "42", "item_4": "21", "item_5": "32", "item_6": "42", "item_7": "64"}
```
`item_3` から始まる = 番号が巻き戻っていない証拠。

### なぜ `validate` は `Any` で `ingest` は狭いのか
- `validate` … Ex1 の `DataStream` が型を知らないまま全プロセッサに同じ呼び方で聞く入口。基底と同一シグネチャが必須
- `ingest` … 検証通過後に呼ばれるので、各プロセッサが自分の型を宣言できる

基底が `Any` だから、`ingest` で引数を狭めても mypy が override エラーを出さない。
`Any` は双方向に互換とみなされるため。もし基底が具体型だったら:
```
error: Argument 1 of "ingest" is incompatible with supertype "Base"
note: This violates the Liskov substitution principle
```
引数は反変・戻り値は共変、という原則。**subject が基底に `Any` を選んだ理由がここにある。**

### `Any` の代償
`Any` を書いた場所では型チェックが無効になる。実際、`isinstance(value, (value, str))` という
誤りを mypy は見逃し、実行して初めて `TypeError` で発覚した。
→ mypy と実行テストは代替関係ではなく**補完関係**。

### 例外階層
```
ProcessorError          基底。呼び側は except ProcessorError でまとめて捕まえられる
├── InvalidDataError    ingest が受け付けられないデータを渡された
└── NoDataError         取り出せるデータがない
```
メッセージはドメインの言葉で書く(`"Improper numeric data"`)。
`Got exception: ` の接頭辞はテストスクリプト側が付けるので、例外自身には含めない。

### 重複について
3クラスで `validate`/`ingest` の形が同じなのは意図的。
subject が「2つの抽象メソッドを各特化クラスでオーバーライド」と指定しているので減らせない。
共通部分(`_store` の採番・`output` の取り出し)は既に基底に上げてある。

### LogProcessor がキー名を検証しない件
`_is_log` は「dict であり、キーも値も文字列」という**構造**で判定しており、
キー名が `log_level` / `log_message` であることは見ていない。
そのため次が True になる:

```python
log.validate({'bad': 'data'})   # True
```

これは subject 上の欠陥ではない。subject はログデータの形を示しているだけで、
「キー名を検証せよ」とは書いていない。`ingest` も `': '.join(x.values())` と
**値しか使わない**ので、キー名に依存しない実装と一貫している。

評価で聞かれた場合の答え:

> キー名ではなく構造(dict かつキー・値が文字列)で判定している。
> `ingest` は値しか使わないので、キー名に依存しない設計にした。

厳密にしたい場合は `set(value.keys()) == {'log_level', 'log_message'}` を足せばよいが、
その場合「キーの順序や追加フィールドをどう扱うか」という別の判断が必要になる。

---

## 5. 踏んだ罠

### bool は int のサブクラス
```python
isinstance(True, int)    # True   ← 罠
isinstance(42, float)    # False  ← int は float のサブクラスではない
```
`_is_numeric` では **`bool` の除外を先に書く**。順番を逆にすると `True` が数値として通る。
`float` だけ見ると `42` が落ちるので両方チェックが必要。

### isinstance は型しか受け取れない
```python
42 == int             # False  どんな値でも必ず False
42 is int             # False
isinstance(42, int)   # True   ← これが型チェック
```
比較演算子で型は調べられない。`isinstance(値, 型)` という関数を呼ぶ。

### isinstance にパラメータ化ジェネリクスは渡せない
```python
isinstance(d, dict[str, str])  # TypeError: cannot contain a parameterized generic
isinstance(d, dict)            # OK
```
型注釈に書ける型と `isinstance` に渡せる型は別物。添字部分は実行時に消える。

### isinstance(x, dict) は中身を見ない
```python
isinstance({'a': 1}, dict)  # True  ← 値が int なのに通る
```
キーと値の型は自分で確認する:
```python
all(isinstance(k, str) and isinstance(v, str) for k, v in value.items())
```
これは形式主義ではない。`': '.join(...)` が値を `str` と仮定しているので、
検証しないと `TypeError` でクラッシュする。

### list の += は extend
```python
q += "42"        # ['4', '2']   1文字ずつ分解される
q.append("42")   # ['42']
```

### append の引数は1個だけ
```python
q.append(0, '42')    # TypeError: takes exactly one argument (2 given)
q.append((0, '42'))  # OK  ← カッコ2重
```
普通の場所なら `t = 0, '42'` でタプルになるが、**関数呼び出しのカッコの中だけはカンマが
引数の区切りとして先に解釈される**。だから内側にもう1組必要。

### ジェネレータ式 vs for 文
```python
store(str(x) for x in [1,2,3])   # store が1回だけ呼ばれ、generator オブジェクトを受け取る
for x in [1,2,3]: store(str(x))  # store が3回呼ばれる
```
`all(...)` は「1個の bool を受け取る関数に全要素の判定結果をまとめて渡す」→ ジェネレータ式。
`_store` は「1個の文字列を受け取る関数を何度も呼ぶ」→ for 文。役割が逆。

`all(条件(x) for x in コレクション)` の `for` の**手前**が、各要素について計算する式。
ここに `x` とだけ書くと「x が truthy か」を見ることになり、型判定にならない。

### list は invariant
```python
data = [1, 2, 3]                      # 推論: list[int]
numeric.ingest(data)                  # NG: list[int] は list[int|float] ではない
data: list[int | float] = [1, 2, 3]   # OK: 明示する
numeric.ingest([1, 2, 3])             # OK: リテラル直渡しも通る
```
`list` は書き換え可能なので不変(invariant)。もし `list[int]` を `list[int|float]` として
渡せたら、受け取った関数が `3.14` を append でき、呼び出し元の型宣言が嘘になる。
**可変なら不変、読み取り専用なら共変**(`Sequence` は共変)。

### str 自体が反復可能
「リストか」の判定を「反復できるか」で書くと、`'Hello'` が `'H','e','l','l','o'` に分解される。
`isinstance(data, list)` で書けばこの罠は踏まない。

### 空のコレクションは all() で True(vacuous truth)
`all([])` は `True`。なので `validate([])` と `validate({})` は True になる。
実害はないが「空を受け付ける判断をした」と言えるようにしておく。

### 継承したメソッドは self で呼ぶ
```python
self._store(...)      # 継承したメソッドをただ呼ぶ
super()._store(...)   # 自分が同名メソッドを上書きしているとき、親側の実装を呼ぶ
```
`_store` は上書きしていないので `self`。`super()` が要るのは Ex3 の多重継承で
`Shiftling(Creature, TransformCapability)` の `__init__` を書くときなど。

### -> bool なら全経路で bool を返す
`return` に到達しない経路があると Python は暗黙に `None` を返し、宣言と食い違う。
mypy の `Missing return statement [return]` がこれ。
`None` が返ると Ex1 の `if p.validate(e):` が静かに False 扱いになり、原因が追いにくいバグになる。

---

## 6. mypy / flake8

目標状態: **mypy のエラーは1件だけ**。

```
error: Argument 1 to "ingest" of "NumericProcessor" has incompatible type "str";
       expected "int | float | list[int | float]"  [arg-type]
```

これは `numeric.ingest("foo")` の行で、subject が「意図的」と明言している警告。
`# type: ignore` で消さない。

> 事前の検証なしで ingest に無効なデータを渡し、例外が送出されることを確認する。
> これにより mypy の警告が出るが、意図的なものである

説明: シグネチャを狭めたから型チェッカが**静的に**警告でき、それでも実行時に渡されたら
例外で止める。**二重の防御**になっている。

検査コマンド:
```bash
flake8 . && mypy --strict .
```

---

## 7. ポリモーフィズムの実物

同じシグネチャ・同じ呼び方で、答えがクラスごとに変わる:

| 入力 | numeric | text | log |
|---|---|---|---|
| `42` | True | False | False |
| `'Hello'` | False | True | False |
| `[3.14, -1]` | True | False | False |
| `['Hi', 'five']` | False | True | False |
| `{'log_level': 'INFO', ...}` | False | False | True |
| `True` | False | False | False |

Ex1 の `DataStream` はこれを使って振り分けるだけで、型判定を自分では一切やらない。

```
各要素 e について:
    登録済みプロセッサ p を順番に見る:
        if p.validate(e):
            p.ingest(e); 次の要素へ
    誰も True を返さなかった → "DataStream error - Can't process element in stream: ..."
```

`validate` のクラス別実装そのものが振り分けロジックになっている。

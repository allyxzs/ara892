.PHONY: build test demo grafico serve assets check clean

build:
	python3 -m compileall -q src

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara892 demo

grafico:
	./bin/ara892 grafico assets/grafico.svg

serve:
	./bin/ara892 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara892 demo > /dev/null
	./bin/ara892 plano exemplo/muro.json > /dev/null
	./bin/ara892 grafico /tmp/grafico-892.svg
	diff assets/grafico.svg /tmp/grafico-892.svg

clean:
	find . -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true

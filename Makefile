.PHONY: build test preview
build:
	python3 build.py

test:
	python3 -m unittest discover -s tests -v

preview: build
	python3 -m http.server 8765 --bind 127.0.0.1

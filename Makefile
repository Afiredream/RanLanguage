# 把 源码/ 打包成单个 .py 文件，并安装到 ~/bin/燃
#
#   make          生成 燃.py 并安装到 ~/bin/燃
#   make clean    只删除生成的 燃.py（不卸载 ~/bin/燃）
#   make uninstall 卸载 ~/bin/燃

PYTHON ?= python3
SRC := 源码
BUILD := 燃.py
INSTALL := $(HOME)/bin/燃
SOURCE_FILES := $(wildcard $(SRC)/*.py) $(wildcard 模块/*.模块) 打包单文件.py

.PHONY: all install clean uninstall

all: install

install: $(INSTALL)

$(INSTALL): $(BUILD) | $(HOME)/bin
	install -m 755 $(BUILD) $(INSTALL)

$(HOME)/bin:
	mkdir -p $(HOME)/bin

$(BUILD): $(SOURCE_FILES)
	$(PYTHON) 打包单文件.py $(BUILD)

clean:
	rm -f $(BUILD)

uninstall:
	rm -f $(INSTALL)

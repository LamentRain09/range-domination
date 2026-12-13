CXX ?= c++
CXXFLAGS ?= -O3 -Wall -Wextra -pedantic
PDFLATEX ?= pdflatex
PAPER := range-domination
BUILD := build

.PHONY: all paper check clean
all: paper check

paper: | $(BUILD)
	$(PDFLATEX) -halt-on-error -interaction=nonstopmode -output-directory=$(BUILD) $(PAPER).tex
	$(PDFLATEX) -halt-on-error -interaction=nonstopmode -output-directory=$(BUILD) $(PAPER).tex
	cp $(BUILD)/$(PAPER).pdf $(PAPER).pdf

check: $(BUILD)/verify
	./$(BUILD)/verify > $(BUILD)/observed.txt
	cat $(BUILD)/observed.txt
	diff -u checks/expected.txt $(BUILD)/observed.txt

$(BUILD)/verify: checks/verify.cpp | $(BUILD)
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -std=c++17 $< -o $@

$(BUILD):
	mkdir -p $(BUILD)

clean:
	rm -f $(BUILD)/verify $(BUILD)/observed.txt $(BUILD)/$(PAPER).aux $(BUILD)/$(PAPER).log $(BUILD)/$(PAPER).out $(BUILD)/$(PAPER).pdf

package main

import (
	"bytes"
	"fmt"
	"os"
	"os/exec"
	"regexp"
)

// Definições de ferramentas para o Gemini em Go

func searchWebTool(query string) string {
	return callPythonBridge("/search " + query)
}

func playMediaTool(query string) string {
	return callPythonBridge("/play " + query)
}

func getWeatherTool(city string) string {
	return callPythonBridge("/clima " + city)
}

func saveNoteTool(content string, category string, level string) string {
	return callPythonBridge(fmt.Sprintf("/remember %s (Categoria: %s, Level: %s)", content, category, level))
}

func searchMemoryTool(query string) string {
	return callPythonBridge("/memo " + query) // Nota: /memo lista todas, mas podemos adaptar
}

func openLinksTool(category string) string {
	links := map[string][]string{
		"youtube": {
			"https://www.youtube.com",
			"https://studio.youtube.com",
			"https://www.youtube.com/feed/subscriptions",
		},
		"social": {
			"https://web.whatsapp.com",
			"https://web.telegram.org",
			"https://www.instagram.com",
		},
		"dev": {
			"https://github.com",
			"https://stackoverflow.com",
			"https://chatgpt.com",
			"https://claude.ai",
		},
		"news": {
			"https://news.google.com",
			"https://g1.globo.com",
			"https://www.cnnbrasil.com.br",
		},
	}

	urls, ok := links[category]
	if !ok {
		return "Categoria de links não encontrada."
	}

	for _, url := range urls {
		exec.Command("cmd", "/c", "start", url).Run()
	}

	return fmt.Sprintf("Abrindo %d links da categoria %s.", len(urls), category)
}

// callPythonBridge executa o main.py no modo CLI e captura o output
func callPythonBridge(input string) string {
	cmd := exec.Command("python", "main.py", input)
	cmd.Dir = ".." // Resolve a partir do root

	var out bytes.Buffer
	cmd.Stdout = &out
	cmd.Stderr = os.Stderr

	err := cmd.Run()
	if err != nil {
		return fmt.Sprintf("Erro ao acessar ferramenta Python: %v", err)
	}

	res := out.String()
	// Limpeza básica para garantir integridade do UTF-8 e remover ANSI se houver
	return cleanOutput(res)
}

func cleanOutput(s string) string {
	// Regexp para capturar códigos ANSI (Rich, cores, etc)
	re := regexp.MustCompile("[\u001B\u009B][[\\]()#;?]*(?:(?:(?:[a-zA-Z\\d]*(?:;[-a-zA-Z\\d\\/#&.:=?%@~]*)*)?\u0007)|(?:(?:\\d{1,4}(?:;\\d{0,4})*)?[\\dA-PR-TZcf-ntqry=><~]))")
	return re.ReplaceAllString(s, "")
}

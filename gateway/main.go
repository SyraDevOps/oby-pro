package main

import (
	"bufio"
	"bytes"
	"context"
	"fmt"
	"os"
	"os/exec"
	"strings"
	"time"

	"github.com/fatih/color"
	"github.com/google/generative-ai-go/genai"
	"google.golang.org/api/option"
)

func main() {
	cfg, err := LoadConfig()
	if err != nil {
		color.Red("Erro ao carregar configuração: %v", err)
		return
	}

	if cfg.APIKey == "" {
		color.Red("GEMINI_API_KEY não encontrada no .env")
		return
	}

	ctx := context.Background()
	client, err := genai.NewClient(ctx, option.WithAPIKey(cfg.APIKey))
	if err != nil {
		color.Red("Erro ao criar cliente Gemini: %v", err)
		return
	}
	defer client.Close()

	model := client.GenerativeModel(cfg.ModelName)
	model.SystemInstruction = &genai.Content{
		Parts: []genai.Part{genai.Text(cfg.Persona)},
	}

	// Registro de Ferramentas SOTA v2.0
	model.Tools = []*genai.Tool{
		{
			FunctionDeclarations: []*genai.FunctionDeclaration{
				{
					Name:        "search_web",
					Description: "Busca profunda na rede mundial para obter informações em tempo real.",
					Parameters: &genai.Schema{
						Type: genai.TypeObject,
						Properties: map[string]*genai.Schema{
							"query": {Type: genai.TypeString, Description: "O termo de busca."},
						},
						Required: []string{"query"},
					},
				},
				{
					Name:        "play_media",
					Description: "Abre o YouTube ou player de mídia para reproduzir música ou vídeos.",
					Parameters: &genai.Schema{
						Type: genai.TypeObject,
						Properties: map[string]*genai.Schema{
							"query": {Type: genai.TypeString, Description: "O que reproduzir."},
						},
						Required: []string{"query"},
					},
				},
				{
					Name:        "get_weather",
					Description: "Consulta as condições climáticas de uma cidade.",
					Parameters: &genai.Schema{
						Type: genai.TypeObject,
						Properties: map[string]*genai.Schema{
							"city": {Type: genai.TypeString, Description: "Nome da cidade."},
						},
						Required: []string{"city"},
					},
				},
				{
					Name:        "save_note",
					Description: "Arquiva uma nota ou fato importante no núcleo de memória.",
					Parameters: &genai.Schema{
						Type: genai.TypeObject,
						Properties: map[string]*genai.Schema{
							"content":  {Type: genai.TypeString, Description: "O conteúdo para lembrar."},
							"category": {Type: genai.TypeString, Description: "Categoria (ex: user_pref, fact)."},
						},
						Required: []string{"content"},
					},
				},
				{
					Name:        "mouse_control",
					Description: "Controla o movimento do mouse no sistema (up, down, left, right, scroll).",
					Parameters: &genai.Schema{
						Type: genai.TypeObject,
						Properties: map[string]*genai.Schema{
							"action": {Type: genai.TypeString, Description: "Ação: 'up', 'down', 'left', 'right', 'scroll'."},
							"value":  {Type: genai.TypeInteger, Description: "Quantidade de pixels ou scroll."},
						},
						Required: []string{"action", "value"},
					},
				},
				{
					Name:        "open_links",
					Description: "Abre múltiplos links úteis baseados em uma categoria (youtube, social, dev, news).",
					Parameters: &genai.Schema{
						Type: genai.TypeObject,
						Properties: map[string]*genai.Schema{
							"category": {Type: genai.TypeString, Description: "Categoria de links."},
						},
						Required: []string{"category"},
					},
				},
				{
					Name:        "play_media",
					Description: "Busca e reproduz músicas ou vídeos do YouTube no navegador.",
					Parameters: &genai.Schema{
						Type: genai.TypeObject,
						Properties: map[string]*genai.Schema{
							"query": {Type: genai.TypeString, Description: "Nome da música ou vídeo."},
						},
						Required: []string{"query"},
					},
				},
				{
					Name:        "search_web",
					Description: "Realiza uma busca profunda na rede por informações atualizadas.",
					Parameters: &genai.Schema{
						Type: genai.TypeObject,
						Properties: map[string]*genai.Schema{
							"query": {Type: genai.TypeString, Description: "Termo de busca."},
						},
						Required: []string{"query"},
					},
				},
			},
		},
	}

	// Histórico de chat e execução automática
	chat := model.StartChat()
	fmt.Println("NEURAL_GATEWAY_READY")
	chat.History = []*genai.Content{}

	// Nota: Em Go, a execução automática exige processar o loop de resposta
	// Mas o SDK simplifica se usarmos o modelo certo.

	planEngine := NewPlanEngine("../storage/plans/")

	color.Cyan("SORY NEURAL GATEWAY v2.0 [GO-CORE]")
	fmt.Println("---------------------------------------")
	fmt.Println("Conversa & Estratégia: Go (Performance)")
	fmt.Println("Automação & Web: Python (Scout/Tools)")
	fmt.Println("---------------------------------------")

	reader := bufio.NewReader(os.Stdin)

	for {
		fmt.Print("\n>>> ")
		userInput, _ := reader.ReadString('\n')
		userInput = strings.TrimSpace(userInput)

		if userInput == "" {
			continue
		}

		if strings.ToLower(userInput) == "sair" || strings.ToLower(userInput) == "/exit" {
			fmt.Println("Desligando sistemas...")
			break
		}

		// Routing logic
		if strings.HasPrefix(userInput, "/") {
			handleCommand(ctx, userInput, cfg, client, planEngine)
			continue
		}

		// Se não for comando, vai para a IA no Go
		handleAIConversation(ctx, userInput, chat)
	}
}

func handleCommand(ctx context.Context, input string, cfg *Config, client *genai.Client, planEngine *PlanEngine) {
	parts := strings.SplitN(input, " ", 2)
	cmd := strings.ToLower(parts[0])
	args := ""
	if len(parts) > 1 {
		args = parts[1]
	}

	switch cmd {
	case "/admin":
		callPythonCore(input)

	case "/garden":
		if args == "" {
			color.Red("Uso: /garden <semente de pensamento>")
			return
		}
		garden := NewGarden(args, cfg, client)
		garden.Run(ctx)

	case "/plan":
		if args == "" {
			planEngine.Visualize()
			return
		}
		res := planEngine.CreatePlan(args)
		color.Green(res)

	case "/add":
		if args == "" {
			color.Red("Uso: /add <label|desc>")
			return
		}
		stepParts := strings.SplitN(args, "|", 2)
		if len(stepParts) < 2 {
			color.Red("Uso: /add <label|desc>")
			return
		}
		res := planEngine.AddStep(stepParts[0], stepParts[1], nil)
		color.Green(res)

	case "/play", "/youtube", "/search", "/clima", "/bolsa", "/crypto", "/wa", "/img", "/sound", "/write", "/arxiv", "/hardware", "/image", "/pulse", "/geo", "/ibge", "/wayback", "/scholar", "/cyber", "/whereami", "/loc", "/qr", "/world", "/hn", "/remember", "/del", "/memo", "/incognito", "/forget":
		// Encaminha para o Python Core
		callPythonCore(input)

	case "/mouse":
		if args == "" {
			color.Red("Uso: /mouse <up|down|left|right|scroll> <valor>")
			return
		}
		p := strings.Split(args, " ")
		if len(p) < 2 {
			color.Red("Uso: /mouse <ação> <valor>")
			return
		}
		val := 0
		fmt.Sscanf(p[1], "%d", &val)
		res := mouseControlTool(p[0], val)
		color.Green(res)

	case "/links":
		if args == "" {
			color.Red("Uso: /links <categoria>")
			return
		}
		res := openLinksTool(args)
		color.Green(res)

	case "/clear":
		// Clear terminal (Windows)
		c := exec.Command("cmd", "/c", "cls")
		c.Stdout = os.Stdout
		c.Run()

	default:
		// Se começar com /, tenta passar para o Python de qualquer forma como fallback silencioso
		if strings.HasPrefix(input, "/") {
			callPythonCore(input)
		}
	}
}

func handleAIConversation(ctx context.Context, input string, chat *genai.ChatSession) {
	start := time.Now()

	color.HiBlack("[Sory está pensando...]")

	resp, err := chat.SendMessage(ctx, genai.Text(input))
	if err != nil {
		color.Red("Erro na Matriz: %v", err)
		return
	}

	// Loop de Function Calling (SOTA MANUAL)
	for {
		if len(resp.Candidates) == 0 || resp.Candidates[0].Content == nil {
			break
		}

		funcCalls := []genai.FunctionCall{}
		for _, part := range resp.Candidates[0].Content.Parts {
			if fn, ok := part.(genai.FunctionCall); ok {
				funcCalls = append(funcCalls, fn)
			}
		}

		if len(funcCalls) == 0 {
			break // Nenhuma ferramenta chamada
		}

		// Executar ferramentas
		var toolResults []genai.Part
		for _, fn := range funcCalls {
			color.HiBlack("[Executando Ferramenta: %s]", fn.Name)
			var result string

			switch fn.Name {
			case "mouse_control":
				action := fmt.Sprintf("%v", fn.Args["action"])
				value := 0
				if v, ok := fn.Args["value"].(float64); ok {
					value = int(v)
				}
				result = mouseControlTool(action, value)
			case "open_links":
				result = openLinksTool(fmt.Sprintf("%v", fn.Args["category"]))
			case "search_web":
				result = searchWebTool(fmt.Sprintf("%v", fn.Args["query"]))
			case "play_media":
				result = playMediaTool(fmt.Sprintf("%v", fn.Args["query"]))
			case "get_weather":
				result = getWeatherTool(fmt.Sprintf("%v", fn.Args["city"]))
			case "save_note":
				result = saveNoteTool(fmt.Sprintf("%v", fn.Args["content"]), fmt.Sprintf("%v", fn.Args["category"]), "ephemeral")
			default:
				result = "Ferramenta desconhecida."
			}

			toolResults = append(toolResults, genai.FunctionResponse{
				Name:     fn.Name,
				Response: map[string]interface{}{"result": result},
			})
		}

		// Enviar resultados de volta
		resp, err = chat.SendMessage(ctx, toolResults...)
		if err != nil {
			color.Red("Erro ao processar resultado da ferramenta: %v", err)
			return
		}
	}

	elapsed := time.Since(start)

	if len(resp.Candidates) > 0 && len(resp.Candidates[0].Content.Parts) > 0 {
		part := resp.Candidates[0].Content.Parts[0]
		color.Cyan("\nSORY:")
		fmt.Println(part)
		color.HiBlack("\n[Gateway Info] Latência: %v | Nodo: Go-Gemini + PythonTools", elapsed)
	}
}

func callPythonCore(input string) {
	color.HiBlack("[Encaminhando para Núcleo Python...]")

	// Executa o comando via Python CLI
	cmd := exec.Command("python", "main.py", input)
	cmd.Dir = ".." // Workspace root

	var out bytes.Buffer
	cmd.Stdout = &out
	cmd.Stderr = os.Stderr

	err := cmd.Run()
	if err != nil {
		color.Red("Erro no Núcleo Python: %v", err)
		return
	}

	fmt.Print(out.String())
}

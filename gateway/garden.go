package main

import (
	"context"
	"fmt"
	"strings"
	"time"

	"github.com/fatih/color"
	"github.com/google/generative-ai-go/genai"
)

type Agent struct {
	Name   string
	Color  *color.Color
	Prompt string
}

type Garden struct {
	Seed    string
	History []string
	Config  *Config
	Client  *genai.Client
}

func NewGarden(seed string, cfg *Config, client *genai.Client) *Garden {
	return &Garden{
		Seed:    seed,
		History: []string{fmt.Sprintln("[ORIGEM]:", seed)},
		Config:  cfg,
		Client:  client,
	}
}

func (g *Garden) Run(ctx context.Context) {
	agents := []Agent{
		{"ESTRATEGISTA", color.New(color.FgGreen, color.Bold), "Analise a viabilidade técnica e o poder desta ideia. Seja frio, pragmático e calculista."},
		{"CRÍTICO", color.New(color.FgRed, color.Bold), "Aponte as contradições, riscos sistêmicos e falhas burguesas. Seja impiedoso e cético."},
		{"SORY_SÍNTESE", color.New(color.FgCyan, color.Bold), "Sintetize os pontos, traga a dialética marxista e eleve a discussão para o nível soberano."},
	}

	model := g.Client.GenerativeModel(g.Config.ModelName)

	color.Magenta("\n--- JARDIM DE IDEIAS: %s ---\n", strings.ToUpper(g.Seed))
	fmt.Println("O subconsciente está em debate. Pressione CTRL+C se necessário (ou aguarde a cristalização).")

	for i := 0; i < 6; i++ { // 2 rounds of debate
		agent := agents[i%len(agents)]

		contextSnippet := ""
		if len(g.History) > 5 {
			contextSnippet = strings.Join(g.History[len(g.History)-5:], "\n")
		} else {
			contextSnippet = strings.Join(g.History, "\n")
		}

		prompt := fmt.Sprintf("Você é o agente %s. %s\nConsidere o progresso do debate: '%s'\nResponda ou contribua com no máximo 18 palavras. Seja denso, técnico e dialético.",
			agent.Name, agent.Prompt, contextSnippet)

		resp, err := model.GenerateContent(ctx, genai.Text(prompt))
		if err != nil {
			g.History = append(g.History, fmt.Sprintf("[ERRO]: Sincronia perdida com %s", agent.Name))
			continue
		}

		if len(resp.Candidates) > 0 && len(resp.Candidates[0].Content.Parts) > 0 {
			part := resp.Candidates[0].Content.Parts[0]
			reply := strings.TrimSpace(fmt.Sprintf("%v", part))
			reply = strings.ReplaceAll(reply, "\n", " ")

			agent.Color.Printf("[%s]: ", agent.Name)
			fmt.Println(reply)

			g.History = append(g.History, fmt.Sprintf("[%s]: %s", agent.Name, reply))
		}

		time.Sleep(2 * time.Second)
	}

	g.Crystallize(ctx, model)
}

func (g *Garden) Crystallize(ctx context.Context, model *genai.GenerativeModel) {
	color.Yellow("\n🌀 Cristalizando o Nexo Subvovetorial...")

	fullHistory := strings.Join(g.History, "\n")
	prompt := fmt.Sprintf("Analise o debate ocorrido no Jardim de Ideias sobre '%s'.\nHISTÓRICO:\n%s\n\nExtraia o nexo final: uma verdade absoluta, tática e dialética que resuma a conclusão desse subconsciente.\nSeja concisa (máximo 25 palavras). Use um tom de luxo intelectual, soberania e elegância sory.",
		g.Seed, fullHistory)

	resp, err := model.GenerateContent(ctx, genai.Text(prompt))
	if err != nil {
		color.Red("Erro na cristalização: %v", err)
		return
	}

	if len(resp.Candidates) > 0 && len(resp.Candidates[0].Content.Parts) > 0 {
		part := resp.Candidates[0].Content.Parts[0]
		nexo := strings.TrimSpace(fmt.Sprintf("%v", part))

		color.Cyan("\n--- MISSIVA DO SUBCONSCIENTE ---\n")
		fmt.Println(nexo)
		color.Cyan("--------------------------------\n")

		// Aqui poderíamos salvar em um log ou memória
	}
}

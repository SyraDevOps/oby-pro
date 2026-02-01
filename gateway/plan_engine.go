package main

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"time"

	"github.com/fatih/color"
)

type PlanNode struct {
	ID          int    `json:"id"`
	Label       string `json:"label"`
	Description string `json:"description"`
	Parent      *int   `json:"parent"`
	Status      string `json:"status"` // pending, doing, done
}

type StrategicPlan struct {
	ID        string     `json:"id"`
	Goal      string     `json:"goal"`
	CreatedAt time.Time  `json:"created_at"`
	Status    string     `json:"status"`
	Nodes     []PlanNode `json:"nodes"`
}

type PlanEngine struct {
	StoragePath string
	CurrentPlan *StrategicPlan
}

func NewPlanEngine(storagePath string) *PlanEngine {
	if storagePath == "" {
		storagePath = "../storage/plans/"
	}
	os.MkdirAll(storagePath, 0755)
	return &PlanEngine{StoragePath: storagePath}
}

func (e *PlanEngine) CreatePlan(goal string) string {
	planID := time.Now().Format("20060102_150405")
	e.CurrentPlan = &StrategicPlan{
		ID:        planID,
		Goal:      strings.ToUpper(goal),
		CreatedAt: time.Now(),
		Status:    "active",
		Nodes:     []PlanNode{},
	}

	e.AddStep("NÚCLEO ESTRATÉGICO", goal, nil)
	e.SavePlan()
	return fmt.Sprintf("Arquitetura '%s' iniciada. ID: %s", goal, planID)
}

func (e *PlanEngine) AddStep(label, description string, parentID *int) string {
	if e.CurrentPlan == nil {
		return "Erro: Nenhum plano ativo. Use /plan <meta> para iniciar."
	}

	node := PlanNode{
		ID:          len(e.CurrentPlan.Nodes),
		Label:       strings.ToUpper(label),
		Description: description,
		Parent:      parentID,
		Status:      "pending",
	}
	e.CurrentPlan.Nodes = append(e.CurrentPlan.Nodes, node)
	e.SavePlan()
	return fmt.Sprintf("Nó '%s' integrado à estrutura estratégica.", label)
}

func (e *PlanEngine) SavePlan() {
	if e.CurrentPlan == nil {
		return
	}
	path := filepath.Join(e.StoragePath, e.CurrentPlan.ID+".json")
	data, _ := json.MarshalIndent(e.CurrentPlan, "", "    ")
	os.WriteFile(path, data, 0644)
}

func (e *PlanEngine) Visualize() {
	if e.CurrentPlan == nil {
		color.Red("Nenhum plano carregado.")
		return
	}

	color.Cyan("\n🎯 ESTRUTURA ESTRATÉGICA: %s", e.CurrentPlan.Goal)
	color.White("-------------------------------------------")

	for _, node := range e.CurrentPlan.Nodes {
		statusIcon := "[ ]"
		if node.Status == "done" {
			statusIcon = "[x]"
		}

		indent := ""
		if node.Parent != nil {
			indent = "   └── "
		}

		statusColor := color.New(color.FgYellow)
		if node.Status == "done" {
			statusColor = color.New(color.FgGreen)
		}

		statusColor.Printf("%s%s #%d %s\n", indent, statusIcon, node.ID, node.Label)
		color.HiBlack("%s    %s\n", indent, node.Description)
	}
	fmt.Println()
}

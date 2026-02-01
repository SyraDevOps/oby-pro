package main

import (
	"fmt"
	"syscall"
	"unsafe"
)

var (
	user32           = syscall.NewLazyDLL("user32.dll")
	procSetCursorPos = user32.NewProc("SetCursorPos")
	procGetCursorPos = user32.NewProc("GetCursorPos")
	procMouseWheel   = user32.NewProc("mouse_event")
)

type point struct {
	x, y int32
}

const (
	MOUSEEVENTF_WHEEL = 0x0800
)

func moveMouse(dx, dy int) string {
	var p point
	_, _, _ = procGetCursorPos.Call(uintptr(unsafe.Pointer(&p)))

	newX := p.x + int32(dx)
	newY := p.y + int32(dy)

	_, _, _ = procSetCursorPos.Call(uintptr(newX), uintptr(newY))

	return fmt.Sprintf("Mouse movido para: %d, %d", newX, newY)
}

func scrollMouse(amount int) string {
	// mouse_event(MOUSEEVENTF_WHEEL, 0, 0, amount, 0)
	_, _, _ = procMouseWheel.Call(
		uintptr(MOUSEEVENTF_WHEEL),
		0,
		0,
		uintptr(amount),
		0,
	)
	return fmt.Sprintf("Scroll executado: %d", amount)
}

func mouseControlTool(action string, value int) string {
	switch action {
	case "up":
		return moveMouse(0, -value)
	case "down":
		return moveMouse(0, value)
	case "left":
		return moveMouse(-value, 0)
	case "right":
		return moveMouse(value, 0)
	case "scroll":
		return scrollMouse(value)
	default:
		return "Ação de mouse desconhecida."
	}
}

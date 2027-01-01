using System.Collections.Generic;
using Unity.VisualScripting;
using UnityEditor;
using UnityEngine;
using UnityEngine.EventSystems;

public class EndingMinigameInteract : MonoBehaviour, IInteract
{

    [Header("Properties")]
    private bool playerNear=false;

    [Header("Minigame")]
    [SerializeField] private GameObject minigamePrefab;
    [SerializeField] private TaskList taskList;

    [SerializeField] private CanvasGroup gameUI;
    [SerializeField] private CanvasGroup effectsUI;
    [SerializeField] private List<GameObject> joao;

    public void Interaction()
    {
        if (!playerNear) return;

        if (TaskManager.Instance.currentTask != taskList)
        {
            Debug.Log("Não é a tarefa.");
            return;
        }

        if (minigamePrefab != null)
        {
            PauseMenu.Instance.onEnding=true;
            PauseMenu.Instance.SetCanvas(gameUI,false);
            PauseMenu.Instance.SetCanvas(effectsUI,false);
            MinigameManager.Instance.OpenMinigame(minigamePrefab);
            MenuCamera.Instance.ChangeCamera((int)EndingManager.Instance.currentEnding);
            joao[0].SetActive(false);
            joao[(int)EndingManager.Instance.currentEnding].SetActive(true);
        }
        else
        {
            Debug.LogWarning("Sem minigame atribuido.");
        }
    }

    public void OnTriggerEnter()
    {
        playerNear=true;
    }

    public void OnTriggerExit()
    {
        playerNear=false;
    }
}

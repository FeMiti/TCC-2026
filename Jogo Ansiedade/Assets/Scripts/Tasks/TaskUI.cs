using UnityEngine;
using TMPro;
using System.Text.RegularExpressions;

public class TaskUI : MonoBehaviour
{

    [SerializeField] private TMP_Text numberRemainingTasksText;

    [SerializeField] private TMP_Text currentTaskText; 

    public void UpdateTaskText(int remaining)
    {
        numberRemainingTasksText.text="Tarefas Restantes: " + remaining;
        
        currentTaskText.text=Regex.Replace(TaskManager.Instance.currentTask.ToString(),"(\\B[A-Z])"," $1");
    }
}

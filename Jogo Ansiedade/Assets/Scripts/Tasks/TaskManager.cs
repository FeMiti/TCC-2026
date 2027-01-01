using UnityEngine;
using System.Collections.Generic;
using Unity.VisualScripting;
using System.Runtime.CompilerServices;

public class TaskManager : MonoBehaviour
{

    public static TaskManager Instance;

    [SerializeField] public List<TaskList> allTasks;

    [SerializeField] private List<TaskList> allCompulsions;

    [SerializeField] private List<TaskList> allEndings;

    private List<TaskList> remainingTasks = new List<TaskList>();

    public TaskList currentTask{get; private set;}

    private TaskUI taskUI;
    private ClockUI clockUI;

    private bool lastWasCompulsion=false;

    private void Awake()
    {
        Instance = this;

        remainingTasks = new List<TaskList>(allTasks);

        taskUI = GetComponentInChildren<TaskUI>();
        clockUI = GetComponentInChildren<ClockUI>();
    }

    private void Start()
    {
        PickNextTask();
    }

    public void CompleteTask(TaskList completed)
    {
        if(completed != currentTask) return;

        remainingTasks.Remove(completed);
        DDAController.Instance.dados.tarefas_restantes--;

        if (!lastWasCompulsion)
        {
            ClockManager.Instance.timesSinceLastTask=0;
        }

        PickNextTask();
    }

    public void PickNextTask()
    {
        if (remainingTasks.Count == 0)
        {
            currentTask = TaskList.None;
            EndingManager.Instance.EndGame(EndingList.TasksCompleted);
            return;
        }

        if(!lastWasCompulsion)
        {
            int modificadorChance;
            if(DDAController.Instance.dificuldadeAtual<=1)
                modificadorChance=0;
            else
                modificadorChance=1;
            
            int roll = Random.Range(0,2);
            int anxietyLevel = (int)AnxietyManager.Instance.currentState;
            Debug.Log(roll + " " + anxietyLevel + " " + modificadorChance);
            if(roll+anxietyLevel+modificadorChance>=3)
            {
                PickNextCompulsion();
                return;
            }
        }

        int rand = Random.Range(0,remainingTasks.Count);
        currentTask=remainingTasks[rand];

        taskUI.UpdateTaskText(remainingTasks.Count);
        ThoughtManager.Instance.Pensar(currentTask,AnxietyManager.Instance.currentState,ThoughtTypes.NextTask);
        lastWasCompulsion=false;
    }

    private void PickNextCompulsion()
    {
        int rand = Random.Range(0,allCompulsions.Count);
        currentTask=allCompulsions[rand];

        taskUI.UpdateTaskText(remainingTasks.Count);
        ThoughtManager.Instance.Pensar(currentTask,AnxietyManager.Instance.currentState,ThoughtTypes.NextTask);
        lastWasCompulsion=true;
    }

    public void PickEndingTask()
    {
        currentTask=allEndings[(int)EndingManager.Instance.currentEnding];

        taskUI.UpdateTaskText(0);
        ThoughtManager.Instance.Pensar(currentTask,AnxietyManager.Instance.currentState,ThoughtTypes.NextTask);
    }
}

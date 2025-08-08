#!/usr/bin/env python3

import argparse
from db import TaskRepository
from models import Task

class HourifyCLI:
    def __init__(self):
        self.repo = TaskRepository()

    def run(self):
        parser = argparse.ArgumentParser(
            prog="hourify",
            description="Hourify: A simple CLI to track hours against tasks"
        )
        subparsers = parser.add_subparsers(dest="command", help="Available commands")

        # Command: new
        subparsers.add_parser(
            "new",
            help="Create a new task by entering a name and required hours"
        )

        # Command: edit
        edit = subparsers.add_parser(
            "edit",
            help="Edit a task's name or required hours"
        )
        edit.add_argument("name", help="Name of the task to edit")

        # Command: delete
        delete = subparsers.add_parser(
            "delete",
            help="Delete a task permanently"
        )
        delete.add_argument("name", help="Name of the task to delete")

        # Command: show
        show = subparsers.add_parser(
            "show",
            help="Show detailed info about a specific task"
        )
        show.add_argument("name", help="Name of the task to show")

        # Command: list
        subparsers.add_parser(
            "list",
            help="List all tasks with their logged and required hours"
        )

        # Command: log
        log = subparsers.add_parser(
            "log",
            help="Log hours to a task"
        )
        log.add_argument("name", help="Name of the task to log hours to")
        log.add_argument(
            "--hours", type=float, required=True,
            help="Number of hours to log to the task"
        )

        args = parser.parse_args()

        if args.command is None:
            parser.print_help()
            return

        match args.command:
            case "new":
                self.cmd_new()
            case "edit":
                self.cmd_edit(args.name)
            case "delete":
                self.cmd_delete(args.name)
            case "show":
                self.cmd_show(args.name)
            case "list":
                self.cmd_list()
            case "log":
                self.cmd_log(args.name, args.hours)

            
    def cmd_new(self):
        name = input("Enter task name: ").strip()
        hours = float(input("Enter hours required: "))
        task = Task(name=name, hours_required=hours)
        self.repo.create(task)
        print(f"Task '{name}' created.")

    def cmd_edit(self, name: str):
        task = self.repo.get(name)
        if not task:
            print(f"No task found with name '{name}'")
            return

        new_name = input(f"New name (leave blank to keep '{name}'): ").strip()
        new_hours = input("New required hours (leave blank to keep current): ").strip()

        self.repo.update(
            name,
            new_name=new_name or None,
            new_hours_required=float(new_hours) if new_hours else None
        )
        print(f"Task '{name}' updated.")

    def cmd_delete(self, name: str):
        self.repo.delete(name)
        print(f"Task '{name}' deleted.")

    def cmd_show(self, name: str):
        task = self.repo.get(name)
        if not task:
            print(f"No task found with name '{name}'")
            return

        print(f"Task: {task.name}")
        print(f"Hours Logged: {task.hours_logged}")
        print(f"Hours Required: {task.hours_required}")
        print(f"Status: {'Completed' if task.is_completed else 'Ongoing'}")

    def cmd_list(self):
        tasks = self.repo.list_all()
        if not tasks:
            print("No tasks found.")
            return

        for task in tasks:
            status = "Completed" if task.is_completed else "Ongoing"
            print(f"[{status}] {task.name}: {task.hours_logged}/{task.hours_required} hours")

    def cmd_log(self, name: str, hours: float):
        task = self.repo.get(name)
        if not task:
            print(f"No task found with name '{name}'")
            return

        if task.is_completed:
            print(f"Task '{name}' is already completed.")
            return

        self.repo.log_hours(name, hours)
        updated = self.repo.get(name)

        print(f"Logged {hours} hours to '{name}'.")
        if updated.is_completed:
            print(f"🎉 Task '{name}' is now completed!")
        else:
            remaining = updated.hours_required - updated.hours_logged
            print(f"{remaining:.2f} hours remaining.")


if __name__ == "__main__":
    HourifyCLI().run()

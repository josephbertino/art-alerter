/*
 * art-alerter launcher
 *
 * launchd starts this program instead of /bin/bash. macOS does not let a
 * background job started with /bin/bash read ~/Desktop, ~/Documents or
 * ~/Downloads, so a project kept in one of those folders fails with
 * "Operation not permitted". This program is the one that gets folder access,
 * and macOS passes that access to the bash and python processes it starts.
 *
 *   art-alerter-launcher           run run_art_alerter.sh
 *   art-alerter-launcher --check   access test: no API calls, no email
 *
 * Every build is a new program to macOS, even from unchanged source, and its
 * folder access may need to be granted again.
 */
#include <errno.h>
#include <spawn.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>

#define PROJECT "/Users/josephbertino/Desktop/Workspace/Projects/art-alerter"

extern char **environ;

static char CHECK_CMD[] =
    "echo \"check started $(date)\"; "
    "cd \"" PROJECT "\" || exit 1; "
    "ls >/dev/null && echo 'bash: listed the project folder' || exit 1; "
    "head -c 1 run_art_alerter.sh >/dev/null && echo 'bash: read run_art_alerter.sh' || exit 1; "
    ".venv/bin/python3 -c \""
    "open('config.json').read(); open('artists.txt').read(); "
    "open('art_alerter.log', 'a').close(); "
    "print('python: read config.json and artists.txt, opened art_alerter.log for writing')\" || exit 1; "
    "echo 'check passed'";

int main(int argc, char *argv[]) {
    char *child_argv[4];

    if (argc == 1) {
        child_argv[0] = "/bin/bash";
        child_argv[1] = PROJECT "/run_art_alerter.sh";
        child_argv[2] = NULL;
    } else if (argc == 2 && strcmp(argv[1], "--check") == 0) {
        child_argv[0] = "/bin/bash";
        child_argv[1] = "-c";
        child_argv[2] = CHECK_CMD;
        child_argv[3] = NULL;
    } else {
        fprintf(stderr, "usage: %s [--check]\n", argv[0]);
        return 64;
    }

    pid_t pid;
    int rc = posix_spawn(&pid, "/bin/bash", NULL, NULL, child_argv, environ);
    if (rc != 0) {
        fprintf(stderr, "launcher: could not start bash: %s\n", strerror(rc));
        return 71;
    }

    int status;
    while (waitpid(pid, &status, 0) < 0) {
        if (errno != EINTR) {
            perror("launcher: waitpid");
            return 71;
        }
    }
    if (WIFEXITED(status)) return WEXITSTATUS(status);
    if (WIFSIGNALED(status)) return 128 + WTERMSIG(status);
    return 1;
}

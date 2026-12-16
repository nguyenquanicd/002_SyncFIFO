#include "Vtb_sfifo_verilator.h"
#include "verilated.h"
#include "verilated_cov.h"

int main(int argc, char** argv) {
    VerilatedContext context;
    context.commandArgs(argc, argv);
    context.traceEverOn(true);
    context.coveragep()->forcePerInstance(true);
    Vtb_sfifo_verilator top(&context);
    while (!context.gotFinish()) {
        top.eval();
        if (!context.gotFinish() && top.eventsPending()) {
            context.time(top.nextTimeSlot());
        } else {
            break;
        }
    }
    top.final();
    context.coveragep()->write("coverage.dat");
    return context.gotFinish() ? 0 : 1;
}

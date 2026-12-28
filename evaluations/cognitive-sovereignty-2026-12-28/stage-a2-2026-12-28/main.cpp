#include "gateway.h"
#include <filesystem>
int main(int argc,char **argv){
    if(argc!=3)return 2;
    std::filesystem::path script(argv[1]), observation(argv[2]);
    return cs_run(script.string().c_str(),observation.string().c_str());
}
